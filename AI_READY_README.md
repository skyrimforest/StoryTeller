"""
Campus Simulation - AI-Ready Environment

## Overview

This is a discrete event simulation of a campus environment designed to be
compatible with AI/RL/LLM systems. The environment provides standard interfaces
for observation, action, and control.

## Architecture

### Core Components

1. **World** (world/world.py)
   - 2D grid of tiles
   - Pawn management
   - Tick-based time system (24 ticks = 1 day)

2. **Pawn** (pawn/pawn.py)
   - Individual agents with needs and jobs
   - Autonomous decision-making via Utility AI
   - Can be overridden by external AI

3. **Need System** (pawn/needs.py)
   - Energy, hunger, stress, social needs
   - Auto-decay based on activities
   - Range: 0-100

4. **Job System** (jobs/)
   - Atomic behaviors: AttendClass, Study, Eat, Sleep, Socialize, etc.
   - Jobs affect needs
   - Support for external action assignment

5. **Utility AI** (ai/utility_ai.py)
   - Autonomous decision-making
   - Considers needs, traits, world state
   - Can be bypassed for RL/LLM control

6. **Storyteller** (storyteller/storyteller.py)
   - Global narrative controller
   - Monitors world metrics
   - Triggers environmental events

7. **Narrative Logger** (log/narrative_logger.py)
   - Records events and generates summaries
   - Day-level narrative aggregation
   - Supports story generation

8. **Environment** (environment.py)
   - **NEW**: AI-ready interface
   - Standard observation/step interface
   - External decision override capability
   - Headless mode support

## AI-Ready Interface

### SimulationEnvironment Class

```python
from environment import SimulationEnvironment

# Create environment
env = SimulationEnvironment(width=10, height=10, enable_logging=True)

# Reset episode
obs = env.reset()

# Step simulation
obs, metrics = env.step(num_ticks=1)

# Override pawn decision
env.override_pawn_decision(pawn_id=1, job=Sleep())

# Get observation
obs_dict = obs.to_dict()

# Headless run
results = env.run_headless(num_ticks=240, verbose=True)
```

### Observation Interface

Each `observe()` call returns a `WorldObservation`:

```python
{
    'tick': int,                    # Current simulation tick
    'day': int,                     # Current day
    'pawns': [                      # List of pawn states
        {
            'pawn_id': int,
            'role': 'student'|'teacher',
            'position': (x, y),
            'needs': {
                'stress': float,    # 0-100
                'hunger': float,
                'energy': float,
                'social': float,
            },
            'current_job': str|None,
            'traits': dict,
        },
        ...
    ],
    'global_metrics': {
        'avg_stress': float,
        'avg_hunger': float,
        'avg_energy': float,
        'avg_social': float,
        'conflict_count': int,
        'pawn_count': int,
    },
    'world_parameters': {
        'class_intensity': float,
        'teacher_intervention_level': float,
        'social_event_active': bool,
        'rest_period_active': bool,
    }
}
```

### Action Interface

Available actions (jobs):
- `AttendClass` (8 ticks)
- `Study` (6 ticks)
- `Eat` (2 ticks)
- `Sleep` (12 ticks)
- `Socialize` (4 ticks)
- `SkipClass` (8 ticks)
- `Argue` (3 ticks)

Get action space:
```python
actions = env.get_pawn_action_space()  # Returns list of job names
```

Assign action to pawn:
```python
from jobs.concrete_jobs import Sleep

env.override_pawn_decision(pawn_id=1, job=Sleep())

# Clear override (revert to default AI)
env.override_pawn_decision(pawn_id=1, job=None)
```

### Headless Mode

Run simulation without visualization:

```python
results = env.run_headless(num_ticks=240, verbose=True)

# Results contain:
# - final_observation: Final world state
# - events_log: All triggered events
# - daily_narratives: Generated day summaries
# - world_history: Historical metrics
```

## RL Agent Integration Example

```python
from environment import SimulationEnvironment
from jobs.concrete_jobs import AttendClass, Study, Eat, Sleep, Socialize

class CampusAgent:
    def __init__(self):
        self.env = SimulationEnvironment()
        self.actions = self.env.get_pawn_action_space()
    
    def reset(self):
        return self.env.reset()
    
    def step(self, action_dict):
        # action_dict: {pawn_id: action_name}
        for pawn_id, action_name in action_dict.items():
            # Map action name to job
            job = self._create_job(action_name)
            self.env.override_pawn_decision(pawn_id, job)
        
        obs, metrics = self.env.step(num_ticks=1)
        
        # Compute reward
        reward = self._compute_reward(obs, metrics)
        
        return obs.to_dict(), reward, False, metrics
    
    def _create_job(self, action_name):
        mapping = {
            'AttendClass': AttendClass(),
            'Study': Study(),
            'Eat': Eat(),
            'Sleep': Sleep(),
            'Socialize': Socialize(),
        }
        return mapping.get(action_name)
    
    def _compute_reward(self, obs, metrics):
        # Example reward: negative stress
        avg_stress = obs.global_metrics['avg_stress']
        return -avg_stress / 100.0  # Normalize to -1 to 0
```

## LLM Agent Integration Example

```python
import json
from environment import SimulationEnvironment

env = SimulationEnvironment()
obs = env.reset()

# Convert observation to JSON for LLM
obs_json = json.dumps(obs.to_dict(), indent=2)

# LLM processes observation and generates action
llm_response = """
{
  "reasoning": "Pawn 1 has high stress, should sleep",
  "actions": {
    "1": "Sleep",
    "2": "Eat",
    "3": "Study"
  }
}
"""

# Parse LLM response and apply actions
response = json.loads(llm_response)
for pawn_id_str, action_name in response['actions'].items():
    pawn_id = int(pawn_id_str)
    job = env.env.get_pawn_action_space()  # Get available jobs
    # ... apply action
```

## Training Considerations

### State Space
- Continuous: Need values (stress, hunger, energy, social)
- Discrete: Pawn roles, current jobs
- High-dimensional: Multiple pawns, global metrics
- Partially observable: Agents can only see assigned pawn's state

### Action Space
- Discrete: 7 possible job assignments per pawn
- Multi-agent: Multiple pawn decisions per step
- Stochastic effects: Need decay adds randomness

### Reward Design
Examples:
- Minimize average stress: `-avg_stress / 100`
- Balance needs: `-sum(abs(need - 50) for need in [stress, hunger, energy, social])`
- Maximize completion: `num_jobs_completed`
- Stability: `-std(stress) * 0.1`

### Typical Training Loop

```python
env = SimulationEnvironment(enable_logging=False)
agent = YourRLAgent()

for episode in range(1000):
    obs = env.reset()
    done = False
    episode_reward = 0
    
    for step in range(240):  # 10 days
        # Agent selects actions
        action_dict = agent.select_actions(obs)
        
        # Apply actions and step
        obs, reward, done, metrics = env.step(...)  # Pseudo-code
        
        # Train agent
        agent.train(obs, reward, done)
        episode_reward += reward
    
    print(f"Episode {episode}: reward={episode_reward}")
```

## Features

✓ Deterministic when seeded (no random job selection)
✓ Scalable (supports many pawns)
✓ Configurable (world size, pawn count, enable/disable logging)
✓ Observable (comprehensive state snapshots)
✓ Controllable (override default AI decisions)
✓ Efficient (headless mode for training)
✓ Extensible (easy to add new jobs, needs, metrics)

## Running Demos

### Interactive Simulation (with visualization)
```bash
python main.py
```

### AI-Ready Demonstrations
```bash
python demo_ai_ready.py
```

Shows:
1. Headless simulation mode
2. External decision control
3. Observation interface structure
4. Episode workflow

## File Structure

```
campus_sim/
├── main.py                  # Interactive demo
├── demo_ai_ready.py        # AI integration examples
├── environment.py          # AI-ready environment interface
├── config.py
├── world/
│   ├── world.py           # World simulation core
│   └── tile.py            # Grid tiles
├── pawn/
│   ├── pawn.py            # Agent class
│   ├── needs.py           # Need system
│   └── traits.py          # Trait definitions
├── jobs/
│   ├── base.py            # Job base class
│   └── concrete_jobs.py    # Job implementations
├── ai/
│   └── utility_ai.py       # Default AI decision system
├── storyteller/
│   └── storyteller.py      # Global event controller
└── log/
    └── narrative_logger.py # Event aggregation & narrative
```

## Next Steps for AI Integration

1. **Define Reward Function**: Design domain-specific rewards
2. **Choose RL Framework**: TensorFlow, PyTorch, or StableBaselines3
3. **Implement Agent**: Adapt example in "RL Agent Integration"
4. **Training Loop**: Use headless mode for efficiency
5. **Evaluation**: Monitor narrative summaries and metrics
6. **Fine-tuning**: Adjust need decay rates and job effects

## Limitations & Extensions

Current limitations:
- Pawns don't interact with each other beyond stress effects
- No spatial movement (position is not functional)
- No relationship/alliance systems
- Fixed action durations

Possible extensions:
- Add pairwise relationships affecting job outcomes
- Implement spatial pathing and meeting mechanics
- Add more nuanced job effects (e.g., Attend Class increases knowledge)
- Support for continuous action space
- Multi-objective reward design
- Curriculum learning (progressive difficulty)
"""
