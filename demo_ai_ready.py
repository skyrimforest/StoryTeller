"""
Headless simulation demonstration - AI-ready mode.

Shows how external AI systems can interact with the simulation environment.
"""

from environment import SimulationEnvironment
from jobs.concrete_jobs import Sleep, Eat, Study, Socialize


def demo_headless_simulation():
    """Demonstrate headless simulation mode (no visualization)."""
    print("="*70)
    print("HEADLESS SIMULATION DEMO")
    print("="*70)
    
    env = SimulationEnvironment(width=10, height=10, enable_logging=True)
    
    # Run headless for 120 ticks (5 days)
    results = env.run_headless(num_ticks=120, verbose=True)
    
    print("\n" + "="*70)
    print("SIMULATION RESULTS")
    print("="*70)
    print(f"\nFinal Observation:")
    final_obs = results['final_observation']
    print(f"  World Tick: {final_obs['tick']}")
    print(f"  World Day: {final_obs['day']}")
    print(f"  Number of Pawns: {len(final_obs['pawns'])}")
    print(f"\nFinal Metrics:")
    for metric, value in final_obs['global_metrics'].items():
        print(f"  {metric}: {value:.1f}")
    
    print(f"\nTotal Events: {len(results['events_log'])}")
    if results['events_log']:
        print("Sample Events:")
        for event in results['events_log'][:3]:
            print(f"  - {event['name']}: {event['description'][:50]}...")
    
    if results['daily_narratives']:
        print(f"\nDaily Narratives Generated: {len(results['daily_narratives'])}")


def demo_external_decision_control():
    """Demonstrate external control of pawn decisions."""
    print("\n" + "="*70)
    print("EXTERNAL DECISION CONTROL DEMO")
    print("="*70)
    
    env = SimulationEnvironment(width=10, height=10, enable_logging=False)
    obs = env.reset()
    
    print(f"\nInitial state: {len(obs.pawn_observations)} pawns")
    print("Available actions:", env.get_pawn_action_space())
    
    # Simulate with external decision override
    print("\n--- Simulating 24 ticks with override (force Pawn 1 to Sleep) ---")
    
    # Override pawn 1 to always sleep
    env.override_pawn_decision(1, Sleep())
    
    for tick in range(24):
        obs, metrics = env.step(num_ticks=1)
        
        if tick % 8 == 0:
            pawn1 = env.get_pawn_by_id(1)
            if pawn1:
                print(f"Tick {env.world.tick}: Pawn 1 - stress={pawn1.needs.get_need('stress').value:.1f}, "
                      f"energy={pawn1.needs.get_need('energy').value:.1f}, "
                      f"job={pawn1.current_job.name if pawn1.current_job else 'None'}")
    
    # Clear override
    env.override_pawn_decision(1, None)
    print("\nOverride cleared. Pawn 1 reverts to default AI decision.")


def demo_observation_interface():
    """Demonstrate the observation interface for RL/LLM systems."""
    print("\n" + "="*70)
    print("OBSERVATION INTERFACE DEMO")
    print("="*70)
    
    env = SimulationEnvironment(enable_logging=False)
    obs = env.reset()
    
    print("\nInitial Observation Structure:")
    print(f"  Tick: {obs.tick}")
    print(f"  Day: {obs.day}")
    print(f"  Number of Pawns: {len(obs.pawn_observations)}")
    
    print("\nPawn Observation Example (Pawn 1):")
    pawn1_obs = obs.pawn_observations[0]
    print(f"  ID: {pawn1_obs.pawn_id}")
    print(f"  Role: {pawn1_obs.role}")
    print(f"  Position: {pawn1_obs.position}")
    print(f"  Needs:")
    for need_name, value in pawn1_obs.needs.items():
        print(f"    {need_name}: {value:.1f}")
    print(f"  Current Job: {pawn1_obs.current_job}")
    print(f"  Traits: {pawn1_obs.traits}")
    
    print("\nGlobal Metrics:")
    for metric, value in obs.global_metrics.items():
        print(f"  {metric}: {value:.1f}")
    
    print("\nWorld Parameters:")
    for param, value in obs.world_parameters.items():
        print(f"  {param}: {value}")
    
    # Step and observe change
    print("\n--- Stepping 1 tick and observing change ---")
    obs_before = obs.pawn_observations[0].needs['stress']
    obs, metrics = env.step(num_ticks=1)
    obs_after = obs.pawn_observations[0].needs['stress']
    
    print(f"Pawn 1 stress before: {obs_before:.1f}")
    print(f"Pawn 1 stress after:  {obs_after:.1f}")
    print(f"Change: {obs_after - obs_before:+.1f}")


def demo_episode_workflow():
    """Demonstrate typical episode workflow for RL agents."""
    print("\n" + "="*70)
    print("EPISODE WORKFLOW DEMO (RL/LLM Interface)")
    print("="*70)
    
    env = SimulationEnvironment(enable_logging=False)
    
    # Reset to start episode
    print("\n1. Reset environment")
    obs = env.reset()
    print(f"   Initial observation received: {len(obs.pawn_observations)} pawns")
    
    # Run a few steps with external control
    print("\n2. Take custom actions for all pawns")
    action_sequence = [
        {1: Sleep(), 2: Study(), 3: Eat(), 4: Socialize()},
        {1: Sleep(), 2: Sleep(), 3: Sleep(), 4: Sleep()},
    ]
    
    for step_idx, actions in enumerate(action_sequence):
        print(f"\n   Step {step_idx + 1}:")
        for pawn_id, action in actions.items():
            env.override_pawn_decision(pawn_id, action)
            print(f"     - Override pawn {pawn_id} with {action.name}")
        
        obs, metrics = env.step(num_ticks=1)
        print(f"     - Metrics: {len(metrics['events'])} events, tick={metrics['world_tick']}")
    
    # Continue with default AI
    print("\n3. Clear overrides and let default AI run")
    for pawn_id in [1, 2, 3, 4]:
        env.override_pawn_decision(pawn_id, None)
    
    for _ in range(5):
        obs, metrics = env.step(num_ticks=1)
    
    print(f"   Ran 5 ticks with default AI")
    print(f"   Current observation: tick={obs.tick}, day={obs.day}")
    
    # Get final state for episode summary
    print("\n4. Episode summary:")
    final_metrics = obs.global_metrics
    print(f"   Final avg_stress: {final_metrics['avg_stress']:.1f}")
    print(f"   Final avg_energy: {final_metrics['avg_energy']:.1f}")


def main():
    """Run all demos."""
    
    # Demo 1: Headless simulation
    demo_headless_simulation()
    
    # Demo 2: External decision control
    demo_external_decision_control()
    
    # Demo 3: Observation interface
    demo_observation_interface()
    
    # Demo 4: Episode workflow
    demo_episode_workflow()
    
    print("\n" + "="*70)
    print("ALL DEMOS COMPLETED")
    print("="*70)
    print("\nThe SimulationEnvironment is ready for AI integration:")
    print("  - RL agents can call observe() for state")
    print("  - RL agents can call step() for transitions")
    print("  - RL agents can call override_pawn_decision() for actions")
    print("  - LLM agents can process observations as JSON/dict")
    print("  - Headless mode supports no-visualization training")


if __name__ == "__main__":
    main()
