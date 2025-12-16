"""
Campus Simulation - Main Entry Point
"""

from world.world import World
from pawn.pawn import Pawn
from storyteller.storyteller import Storyteller
from log.narrative_logger import NarrativeLogger


def main():
    print("校园模拟系统已初始化。")
    
    # Create a world
    world = World(width=10, height=10)
    print(f"\n世界已创建：{world}")
    
    # Create storyteller
    storyteller = Storyteller()
    print("故事讲述者已初始化。")
    
    # Create narrative logger
    narrative_logger = NarrativeLogger()
    print("叙事日志记录器已初始化。")
    
    # Create many pawns to trigger stress events
    print("\n--- 创建 8 个学生模拟压力校园环境 ---")
    for i in range(8):
        role = 'student' if i < 6 else 'teacher'
        traits = {}
        if i % 3 == 0:
            traits['hardworking'] = True
        elif i % 3 == 1:
            traits['lazy'] = True
        else:
            traits['rebellious'] = True
        
        pawn = Pawn(role=role, x=i % 5, y=i // 5, traits=traits)
        world.add_pawn(pawn)
    
    print(f"已创建 {len(world.pawns)} 个角色")
    
    # Run simulation for multiple days
    print("\n--- 模拟 240 个时刻（10 天），由故事讲述者持续监控 ---")
    
    previous_day = 0
    pawn_states_snapshot = {}  # Track pawn state changes
    
    for tick in range(240):
        world.step()
        
        # Track job completions
        for pawn in world.pawns:
            if pawn.current_job:
                job_key = f"pawn_{pawn.id}_job"
                if job_key not in pawn_states_snapshot:
                    pawn_states_snapshot[job_key] = pawn.current_job.name
            else:
                # Job was completed this tick if it was previously set
                job_key = f"pawn_{pawn.id}_job"
                if job_key in pawn_states_snapshot:
                    prev_job = pawn_states_snapshot[job_key]
                    narrative_logger.record_event(
                        tick=world.tick,
                        event_type='job_completed',
                        description=f"Pawn {pawn.id} completed {prev_job}",
                        data={'job_name': prev_job, 'pawn_id': pawn.id}
                    )
                    del pawn_states_snapshot[job_key]
        
        # Check for critical needs
        for pawn in world.pawns:
            stress = pawn.needs.get_need('stress').value
            energy = pawn.needs.get_need('energy').value
            hunger = pawn.needs.get_need('hunger').value
            
            if stress > 80:
                narrative_logger.record_event(
                    tick=world.tick,
                    event_type='need_critical',
                    description=f"Pawn {pawn.id} experiencing high stress",
                    data={'need_name': 'stress', 'pawn_id': pawn.id, 'value': stress}
                )
            
            if energy < 30:
                narrative_logger.record_event(
                    tick=world.tick,
                    event_type='need_critical',
                    description=f"Pawn {pawn.id} is exhausted",
                    data={'need_name': 'energy', 'pawn_id': pawn.id, 'value': energy}
                )
            
            if hunger > 80:
                narrative_logger.record_event(
                    tick=world.tick,
                    event_type='need_critical',
                    description=f"Pawn {pawn.id} is very hungry",
                    data={'need_name': 'hunger', 'pawn_id': pawn.id, 'value': hunger}
                )
        
        # Call Storyteller once per day (every 24 ticks)
        if world.tick % 24 == 0:
            print(f"\n{'='*70}")
            print(f"第 {world.day} 天结束")
            print(f"{'='*70}")
            
            # Get metrics
            metrics = Storyteller.analyze_world(world)
            print(f"\n世界指标：")
            print(f"  平均压力：       {metrics['avg_stress']:6.1f}  (干预阈值=50)")
            print(f"  平均饥饿：       {metrics['avg_hunger']:6.1f}")
            print(f"  平均精力：       {metrics['avg_energy']:6.1f}  (休息阈值=40)")
            print(f"  平均社交：       {metrics['avg_social']:6.1f}  (压力时士气阈值=50)")
            print(f"  冲突事件数：     {metrics['conflict_count']:6d}  (解决阈值=2)")
            print(f"  课程强度：       {world.class_intensity:6.1f}")
            
            # Storyteller evaluates and acts
            print(f"\n故事讲述者行动：")
            storyteller.evaluate_and_act(world)
            
            if storyteller.events_log:
                recent_event = storyteller.events_log[-1]
                # Record major story event
                narrative_logger.record_event(
                    tick=world.tick,
                    event_type='story_event',
                    description=recent_event.description
                )
                print(f"  [事件触发] {recent_event.name}")
                print(f"    {recent_event.description}")
            else:
                print(f"  （本天未触发事件）")
            
            # Generate day narrative
            print(f"\n今日故事：")
            day_narrative = narrative_logger.generate_day_narrative(world, world.day)
            print(day_narrative)
            
            # Show pawn states summary
            print(f"\n角色状态概览（前 4 位）：")
            for pawn in world.pawns[:4]:
                stress = pawn.needs.get_need('stress').value
                energy = pawn.needs.get_need('energy').value
                social = pawn.needs.get_need('social').value
                job_str = f"{pawn.current_job.name}" if pawn.current_job else "无任务"
                print(f"  角色 {pawn.id}: 压力={stress:5.1f}, 精力={energy:5.1f}, 社交={social:5.1f} | {job_str}")
            
            # Reset daily events for next day
            narrative_logger.reset_daily_events()
    
    print(f"\n{'='*70}")
    print(f"模拟已结束")
    print(f"{'='*70}")
    print(f"\n最终世界状态：{world}")
    print(f"\n故事讲述者报告：")
    print(f"  已触发事件总数：{len(storyteller.events_log)}")
    print(f"\n  事件日志：")
    for i, event in enumerate(storyteller.events_log, 1):
        print(f"    {i}. {event.name}")
        print(f"       {event.description}")
    
    # Display full narrative history
    print(narrative_logger.get_narrative_history())


if __name__ == "__main__":
    main()
