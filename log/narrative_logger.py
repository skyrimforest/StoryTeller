"""
Narrative logger module - logs simulation events as narrative.
"""


class DayEvent:
    """Represents a recorded event during a day."""
    
    def __init__(self, tick: int, event_type: str, description: str, data: dict = None):
        """
        Initialize a day event.
        
        Args:
            tick: Tick number when event occurred
            event_type: Type of event (e.g., 'job_assigned', 'need_critical', 'story_event')
            description: Human-readable description
            data: Optional data dictionary
        """
        self.tick = tick
        self.event_type = event_type
        self.description = description
        self.data = data or {}
    
    def __repr__(self) -> str:
        return f"DayEvent(tick={self.tick}, type='{self.event_type}')"


class NarrativeLogger:
    """Aggregates daily events into narrative summaries."""
    
    def __init__(self):
        """Initialize the narrative logger."""
        self.daily_events = []  # Events for current day
        self.narrative_history = []  # Past day narratives
    
    def record_event(self, tick: int, event_type: str, description: str, data: dict = None) -> None:
        """
        Record an event during the day.
        
        Args:
            tick: Tick number
            event_type: Type of event
            description: Description of event
            data: Optional data
        """
        event = DayEvent(tick, event_type, description, data)
        self.daily_events.append(event)
    
    def generate_day_narrative(self, world, day: int) -> str:
        """
        Generate a narrative summary for the day based on recorded events.
        
        Args:
            world: World object for current state
            day: Day number
            
        Returns:
            Narrative string summarizing the day
        """
        if not self.daily_events:
            return f"第 {day} 天：校园平静无波澜。"
        
        # Analyze daily events
        narrative_parts = []
        
        # Day header
        narrative_parts.append(f"\n=== 第 {day} 天摘要 ===\n")
        
        # Count event types
        event_counts = {}
        job_counts = {}
        critical_needs = []
        story_events = []
        
        for event in self.daily_events:
            # Count event types
            event_counts[event.event_type] = event_counts.get(event.event_type, 0) + 1
            
            # Track specific events
            if event.event_type == 'job_completed':
                job_name = event.data.get('job_name', 'unknown')
                job_counts[job_name] = job_counts.get(job_name, 0) + 1
            
            elif event.event_type == 'need_critical':
                critical_needs.append(event.data.get('need_name', 'unknown'))
            
            elif event.event_type == 'story_event':
                story_events.append(event.description)
        
        # Generate narrative sections
        
        # Opening line based on average stress
        avg_stress = self._calculate_metric(world, 'stress')
        if avg_stress > 70:
            narrative_parts.append("校园气氛紧张而压抑，学生压力明显升高。")
        elif avg_stress > 50:
            narrative_parts.append("校园整体压力中等，师生表现出一定的疲惫感。")
        elif avg_stress > 30:
            narrative_parts.append("这一天相对平静，虽然仍有一些挑战出现。")
        else:
            narrative_parts.append("校园度过了轻松而愉快的一天。")
        
        # Activity section
        if job_counts:
            activity_desc = self._describe_activities(job_counts)
            narrative_parts.append(activity_desc)
        
        # Needs section
        if critical_needs:
            needs_count = len(critical_needs)
            if needs_count == 1:
                need_name = self._translate_need(critical_needs[0])
                narrative_parts.append(f"有学生因{need_name}压力过高而感到困扰。")
            else:
                need_names = [self._translate_need(n) for n in set(critical_needs)]
                narrative_parts.append(f"多名学生面临多项需求压力，特别是{', '.join(need_names)}。")
        
        # Story events section
        if story_events:
            narrative_parts.append("\n发生的重大事件：")
            for event_desc in story_events:
                narrative_parts.append(f"  - {event_desc}")
        
        # Closing observation
        avg_energy = self._calculate_metric(world, 'energy')
        avg_social = self._calculate_metric(world, 'social')
        
        if avg_energy < 40:
            narrative_parts.append("\n到了天末，疲惫感弥漫在整个校园。")
        
        if avg_social < 40:
            narrative_parts.append("校园社区显得孤立而疏离。")
        elif avg_social > 80:
            narrative_parts.append("社交互动频繁，同学间的感情纽带得到加强。")
        
        narrative = "\n".join(narrative_parts)
        
        # Store narrative
        self.narrative_history.append({
            'day': day,
            'narrative': narrative,
            'event_count': len(self.daily_events),
            'story_events': len(story_events)
        })
        
        return narrative
    
    def _calculate_metric(self, world, need_name: str) -> float:
        """
        Calculate average need level across all pawns.
        
        Args:
            world: World object
            need_name: Name of the need
            
        Returns:
            Average value
        """
        if not world.pawns:
            return 0.0
        
        total = sum(pawn.needs.get_need(need_name).value for pawn in world.pawns)
        return total / len(world.pawns)
    
    def _describe_activities(self, job_counts: dict) -> str:
        """
        Generate a description of daily activities.
        
        Args:
            job_counts: Dictionary of job names to counts
            
        Returns:
            Narrative description
        """
        descriptions = []
        
        if job_counts.get('AttendClass', 0) > 0:
            count = job_counts['AttendClass']
            if count >= 4:
                descriptions.append("大多数学生坚持上课，学术活动如常进行。")
            else:
                descriptions.append("几名学生参与了课堂学习。")
        
        if job_counts.get('Sleep', 0) > 0:
            count = job_counts['Sleep']
            if count >= 4:
                descriptions.append("众多学生优先选择休息和睡眠。")
        
        if job_counts.get('Eat', 0) > 0:
            count = job_counts['Eat']
            descriptions.append("全天用餐活动频繁，食堂生意繁忙。")
        
        if job_counts.get('Socialize', 0) > 0:
            count = job_counts['Socialize']
            if count >= 3:
                descriptions.append("校园社交活动活跃，学生频繁聚集交流。")
            else:
                descriptions.append("有一些社交互动发生。")
        
        if job_counts.get('Study', 0) > 0:
            count = job_counts['Study']
            descriptions.append("学生投入到自习和学术研究中。")
        
        if job_counts.get('SkipClass', 0) > 0:
            count = job_counts['SkipClass']
            descriptions.append(f"出现了逃课现象（{count} 起事件）。")
        
        if job_counts.get('Argue', 0) > 0:
            count = job_counts['Argue']
            descriptions.append(f"校园内发生了冲突和争执（{count} 次事件）。")
        
        if descriptions:
            return "\n".join(descriptions)
        else:
            return "日常活动平凡而有序。"
    
    def reset_daily_events(self) -> None:
        """Clear daily events for next day."""
        self.daily_events = []
    
    def get_narrative_history(self) -> str:
        """
        Get all recorded narratives.
        
        Returns:
            Formatted history of all day narratives
        """
        if not self.narrative_history:
            return "暂无记录的故事。"
        
        history = "\n" + "="*70 + "\n"
        history += "校园模拟故事集\n"
        history += "="*70 + "\n"
        
        for entry in self.narrative_history:
            history += entry['narrative']
            history += f"\n[记录事件数：{entry['event_count']}，重大事件：{entry['story_events']}]\n"
            history += "-"*70 + "\n"
        
        return history
    
    def _translate_need(self, need_name: str) -> str:
        """Translate need name to Chinese."""
        need_map = {
            'energy': '精力',
            'hunger': '饥饿',
            'stress': '压力',
            'social': '社交'
        }
        return need_map.get(need_name, need_name)
