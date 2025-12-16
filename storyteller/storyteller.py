"""
Storyteller module - generates narrative descriptions of events.
"""


class StoryEvent:
    """Represents a global story event that affects the world."""
    
    def __init__(self, name: str, description: str, effects: dict = None):
        """
        Initialize a story event.
        
        Args:
            name: Name of the event
            description: Human-readable description
            effects: Dictionary of effects on world parameters
        """
        self.name = name
        self.description = description
        self.effects = effects or {}
    
    def __repr__(self) -> str:
        return f"StoryEvent('{self.name}')"


class Storyteller:
    """Global narrative controller that monitors world state and triggers events."""
    
    def __init__(self):
        """Initialize the storyteller."""
        self.events_log = []
        self.stress_warning_triggered = False
        self.conflict_warning_triggered = False
    
    @staticmethod
    def analyze_world(world) -> dict:
        """
        Analyze current world state and compute global metrics.
        
        Args:
            world: World object
            
        Returns:
            Dictionary of metrics
        """
        if not world.pawns:
            return {
                'avg_stress': 0.0,
                'avg_hunger': 0.0,
                'avg_energy': 0.0,
                'avg_social': 0.0,
                'conflict_count': 0,
                'pawn_count': 0,
            }
        
        total_stress = 0.0
        total_hunger = 0.0
        total_energy = 0.0
        total_social = 0.0
        conflict_count = 0
        
        for pawn in world.pawns:
            total_stress += pawn.needs.get_need('stress').value
            total_hunger += pawn.needs.get_need('hunger').value
            total_energy += pawn.needs.get_need('energy').value
            total_social += pawn.needs.get_need('social').value
            
            # Count conflicts (Argue jobs indicate conflict)
            if pawn.current_job and pawn.current_job.name == 'Argue':
                conflict_count += 1
        
        pawn_count = len(world.pawns)
        
        return {
            'avg_stress': total_stress / pawn_count,
            'avg_hunger': total_hunger / pawn_count,
            'avg_energy': total_energy / pawn_count,
            'avg_social': total_social / pawn_count,
            'conflict_count': conflict_count,
            'pawn_count': pawn_count,
        }
    
    def evaluate_and_act(self, world) -> None:
        """
        Evaluate world state and trigger appropriate story events.
        
        Args:
            world: World object
        """
        metrics = self.analyze_world(world)
        
        # Check for high stress levels (threshold: 50)
        if metrics['avg_stress'] > 50:
            if not self.stress_warning_triggered:
                self._trigger_stress_intervention(world, metrics)
                self.stress_warning_triggered = True
        else:
            self.stress_warning_triggered = False
        
        # Check for conflicts
        if metrics['conflict_count'] > 1:
            if not self.conflict_warning_triggered:
                self._trigger_conflict_resolution(world, metrics)
                self.conflict_warning_triggered = True
        else:
            self.conflict_warning_triggered = False
        
        # Check for low morale (low social + high stress)
        if metrics['avg_social'] < 50 and metrics['avg_stress'] > 40:
            self._trigger_morale_boost(world, metrics)
        
        # Check for exhaustion (low energy)
        if metrics['avg_energy'] < 40:
            self._trigger_rest_period(world, metrics)
    
    def _trigger_stress_intervention(self, world, metrics) -> None:
        """Reduce class difficulty to lower stress."""
        event = StoryEvent(
            name="压力干预",
            description=f"校园整体压力过高（平均值={metrics['avg_stress']:.1f}）。管理部门决定取消课程以减轻师生压力。",
            effects={'class_intensity': -0.5}
        )
        
        world.class_intensity = max(0.0, world.class_intensity - 0.5)
        
        self.events_log.append(event)
    
    def _trigger_conflict_resolution(self, world, metrics) -> None:
        """Teacher intervention reduces conflict."""
        event = StoryEvent(
            name="冲突化解",
            description=f"校园发现冲突事件频发（{metrics['conflict_count']} 起）。教师和管理人员介入调解纠纷。",
            effects={'teacher_intervention': 1.0}
        )
        
        # Reduce stress for all pawns by teacher support
        for pawn in world.pawns:
            pawn.needs.get_need('stress').satisfy(5.0)
        
        self.events_log.append(event)
    
    def _trigger_morale_boost(self, world, metrics) -> None:
        """Campus event to boost morale."""
        event = StoryEvent(
            name="士气提升",
            description=f"校园士气低落（社交指数={metrics['avg_social']:.1f}）。学校组织了一场校园文化活动来提升氛围。",
            effects={'social_boost': 1.0}
        )
        
        # Reduce social need for all pawns
        for pawn in world.pawns:
            pawn.needs.get_need('social').satisfy(15.0)
        
        self.events_log.append(event)
    
    def _trigger_rest_period(self, world, metrics) -> None:
        """Extend break period for rest."""
        event = StoryEvent(
            name="休息日",
            description=f"校园疲惫现象明显（平均精力={metrics['avg_energy']:.1f}）。学校宣布放假一天以让师生充分休息。",
            effects={'rest_period': 1.0}
        )
        
        # Boost energy for all pawns
        for pawn in world.pawns:
            pawn.needs.get_need('energy').satisfy(10.0)
        
        self.events_log.append(event)
    
    def get_status(self) -> str:
        """
        Get storyteller status.
        
        Returns:
            String describing recent events
        """
        if not self.events_log:
            return "暂无触发的事件。"
        
        recent_events = self.events_log[-3:]  # Last 3 events
        status = "最近发生的事件：\n"
        for event in recent_events:
            status += f"  - {event.name}：{event.description}\n"
        
        return status
