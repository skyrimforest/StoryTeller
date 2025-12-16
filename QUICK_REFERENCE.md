"""
Campus Simulation - Quick Reference for AI Integration

## Quick Start

### 1. Headless Simulation
```python
from environment import SimulationEnvironment

env = SimulationEnvironment(enable_logging=False)
results = env.run_headless(num_ticks=240, verbose=True)
```

### 2. Manual Control Loop
```python
from environment import SimulationEnvironment
from jobs.concrete_jobs import Sleep, Eat

env = SimulationEnvironment()
obs = env.reset()

# Step through simulation
for tick in range(240):
    obs, metrics = env.step(num_ticks=1)
    
    # Optional: override specific pawns
    if tick == 10:
        env.override_pawn_decision(pawn_id=1, job=Sleep())
```

### 3. Get Observation as Dict (for LLM)
```python
obs = env.observe()
obs_dict = obs.to_dict()  # JSON-serializable dict
```

### 4. RL Gym-like Interface
```python
env = SimulationEnvironment()
obs = env.reset()

for episode in range(100):
    obs = env.reset()
    for step in range(240):
        # Your agent selects actions
        action = agent.select_action(obs)
        
        # Apply action
        for pawn_id, job in action.items():
            env.override_pawn_decision(pawn_id, job)
        
        # Step environment
        obs, metrics = env.step(num_ticks=1)
        
        # Compute reward and train
        reward = compute_reward(obs)
        agent.train(reward)
```

## Key Classes

### SimulationEnvironment
Main interface for AI systems.

**Methods:**
- `reset(pawn_configs)` → WorldObservation
- `observe()` → WorldObservation
- `step(num_ticks)` → (WorldObservation, metrics_dict)
- `override_pawn_decision(pawn_id, job)` → None
- `run_headless(num_ticks, verbose)` → results_dict
- `get_pawn_action_space()` → list[str]
- `get_pawn_by_id(pawn_id)` → Pawn
- `get_all_pawns()` → list[Pawn]

### WorldObservation
State snapshot returned by observe().

**Attributes:**
- `tick`: int - Current simulation tick
- `day`: int - Current day
- `pawn_observations`: list[PawnObservation]
- `global_metrics`: dict
- `world_parameters`: dict

**Method:**
- `to_dict()` → dict (JSON-serializable)

### PawnObservation
Individual pawn state.

**Attributes:**
- `pawn_id`: int
- `role`: str ('student' or 'teacher')
- `position`: tuple (x, y)
- `needs`: dict {'stress', 'hunger', 'energy', 'social'}
- `current_job`: str or None
- `traits`: dict

## Available Jobs

| Job         | Duration | Effect                          |
|-------------|----------|--------------------------------|
| AttendClass | 8 ticks  | -stress +hunger (students)      |
| Study       | 6 ticks  | -stress -energy                 |
| Eat         | 2 ticks  | -hunger -energy (small)         |
| Sleep       | 12 ticks | restore energy, -stress         |
| Socialize   | 4 ticks  | -social -stress                 |
| SkipClass   | 8 ticks  | -stress +hunger +social         |
| Argue       | 3 ticks  | +stress +social                 |

## Decision Override Example

```python
from jobs.concrete_jobs import Sleep, Study, Eat, Socialize

# Override single pawn
env.override_pawn_decision(1, Sleep())

# Override multiple pawns
for pawn_id in [1, 2, 3]:
    env.override_pawn_decision(pawn_id, Study())

# Clear override (revert to default AI)
env.override_pawn_decision(1, None)

# Create job dynamically
job_name = "Sleep"
job_class = {
    "Sleep": Sleep,
    "Study": Study,
    "Eat": Eat,
    "Socialize": Socialize,
}[job_name]
env.override_pawn_decision(1, job_class())
```

## Observation Structure

```json
{
  "tick": 0,
  "day": 0,
  "pawns": [
    {
      "pawn_id": 1,
      "role": "student",
      "position": [0, 0],
      "needs": {
        "stress": 30.0,
        "hunger": 50.0,
        "energy": 80.0,
        "social": 60.0
      },
      "current_job": null,
      "traits": {}
    }
  ],
  "global_metrics": {
    "avg_stress": 30.0,
    "avg_hunger": 50.0,
    "avg_energy": 80.0,
    "avg_social": 60.0,
    "conflict_count": 0.0,
    "pawn_count": 1.0
  },
  "world_parameters": {
    "class_intensity": 1.0,
    "teacher_intervention_level": 0.0,
    "social_event_active": false,
    "rest_period_active": false
  }
}
```

## Reward Function Templates

### Minimize Stress
```python
def reward_minimize_stress(obs):
    avg_stress = obs.global_metrics['avg_stress']
    return -avg_stress / 100.0  # Range: -1 to 0
```

### Balance Needs
```python
def reward_balance_needs(obs):
    needs = ['stress', 'hunger', 'energy', 'social']
    target = 50.0
    deviation = sum(abs(obs.global_metrics[f'avg_{n}'] - target) for n in needs)
    return -deviation / (4 * 100.0)
```

### Energy Conservation
```python
def reward_conserve_energy(obs):
    avg_energy = obs.global_metrics['avg_energy']
    return avg_energy / 100.0  # Range: 0 to 1
```

### Composite Reward
```python
def reward_composite(obs):
    stress_penalty = -0.5 * obs.global_metrics['avg_stress'] / 100
    energy_bonus = 0.3 * obs.global_metrics['avg_energy'] / 100
    social_bonus = 0.2 * obs.global_metrics['avg_social'] / 100
    return stress_penalty + energy_bonus + social_bonus
```

## Common Workflows

### Training Loop (Generic)
```python
from environment import SimulationEnvironment

env = SimulationEnvironment(enable_logging=False)
agent = MyAgent()

for episode in range(episodes):
    obs = env.reset()
    episode_return = 0
    
    for step in range(max_steps):
        # Agent decides
        actions = agent.get_actions(obs)
        
        # Apply actions
        for pawn_id, job in actions.items():
            env.override_pawn_decision(pawn_id, job)
        
        # Step
        obs, metrics = env.step(num_ticks=1)
        
        # Reward
        reward = compute_reward(obs, metrics)
        episode_return += reward
        
        # Learn
        agent.learn(reward, obs)
    
    print(f"Episode {episode}: return={episode_return}")
```

### Evaluation (No Learning)
```python
env = SimulationEnvironment(enable_logging=False)
agent = PretrainedAgent()

test_rewards = []
for trial in range(10):
    obs = env.reset()
    trial_reward = 0
    
    for step in range(240):
        actions = agent.get_actions(obs)  # No learning
        for pawn_id, job in actions.items():
            env.override_pawn_decision(pawn_id, job)
        obs, metrics = env.step(num_ticks=1)
        trial_reward += compute_reward(obs)
    
    test_rewards.append(trial_reward)

print(f"Mean reward: {sum(test_rewards) / len(test_rewards)}")
```

### Monitoring Training
```python
import json

env = SimulationEnvironment(enable_logging=True)
agent = MyAgent()

history = {
    'episodes': [],
    'avg_stress': [],
    'avg_energy': [],
    'events': []
}

for episode in range(100):
    obs = env.reset()
    ep_data = {'stress': [], 'energy': [], 'events': 0}
    
    for step in range(240):
        actions = agent.get_actions(obs)
        for pawn_id, job in actions.items():
            env.override_pawn_decision(pawn_id, job)
        obs, metrics = env.step(num_ticks=1)
        
        ep_data['stress'].append(obs.global_metrics['avg_stress'])
        ep_data['energy'].append(obs.global_metrics['avg_energy'])
        ep_data['events'] += len(metrics['events'])
    
    history['episodes'].append({
        'episode': episode,
        'avg_stress': sum(ep_data['stress']) / len(ep_data['stress']),
        'avg_energy': sum(ep_data['energy']) / len(ep_data['energy']),
        'events': ep_data['events']
    })

# Save history
with open('training_history.json', 'w') as f:
    json.dump(history, f)
```

## Debugging Tips

### Check Default AI Decisions
```python
from ai.utility_ai import UtilityAI

# See what AI would decide for a pawn
pawn = env.get_pawn_by_id(1)
best_job = UtilityAI.decide_best_job(pawn, env.world)
print(f"AI chose: {best_job.name}")
```

### Inspect Pawn State
```python
obs = env.observe()
pawn_obs = obs.pawn_observations[0]
print(f"Pawn {pawn_obs.pawn_id}:")
print(f"  Needs: {pawn_obs.needs}")
print(f"  Job: {pawn_obs.current_job}")
print(f"  Traits: {pawn_obs.traits}")
```

### Track Events
```python
for episode in range(10):
    obs = env.reset()
    all_events = []
    
    for step in range(240):
        obs, metrics = env.step(num_ticks=1)
        all_events.extend(metrics['events'])
    
    print(f"Episode {episode}: {len(all_events)} events")
    for event in all_events:
        print(f"  - {event['type']}: {event['name']}")
```

## FAQ

**Q: Can I have different action spaces for different pawns?**
A: Yes, you can check pawn role before assigning jobs.

**Q: How do I add a new job?**
A: Create a subclass of Job in jobs/concrete_jobs.py and add it to UtilityAI.AVAILABLE_JOBS.

**Q: Can agents communicate?**
A: Currently no, but you can monitor global_metrics and adjust world_parameters via Storyteller.

**Q: How do I change simulation speed?**
A: Call step(num_ticks=N) with N > 1 to advance multiple ticks at once.

**Q: Is the simulation deterministic?**
A: Default AI uses deterministic utility scores, so same pawn state = same decision.

**Q: Can I visualize training?**
A: Use narrative_logger to generate summaries, or export metrics to plot.
"""
