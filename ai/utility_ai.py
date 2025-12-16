"""
Utility AI module - handles decision making for agents.
"""

from jobs.concrete_jobs import AttendClass, Study, Eat, Sleep, Socialize, SkipClass, Argue


def _create_job_instance(job_name: str):
    """Factory function to create fresh job instances."""
    job_map = {
        'AttendClass': AttendClass,
        'Study': Study,
        'Eat': Eat,
        'Sleep': Sleep,
        'Socialize': Socialize,
        'SkipClass': SkipClass,
        'Argue': Argue,
    }
    job_class = job_map.get(job_name)
    if job_class:
        return job_class()
    return None


class UtilityAI:
    """Utility-based AI for Pawn decision making."""
    
    # Available job names for decision making
    AVAILABLE_JOBS = ['AttendClass', 'Study', 'Eat', 'Sleep', 'Socialize', 'SkipClass', 'Argue']
    
    @staticmethod
    def calculate_job_utility(pawn, job, world=None) -> float:
        """
        Calculate utility score for a given job for a pawn.
        
        Score considers:
        - Need satisfaction potential
        - Current need levels
        - Pawn traits
        - Job duration/efficiency
        - World parameters (class intensity, etc)
        
        Args:
            pawn: Pawn object
            job: Job object
            world: Optional World object for global context
            
        Returns:
            Utility score (higher is better)
        """
        score = 0.0
        
        # Get current need values
        energy = pawn.needs.get_need('energy').value
        hunger = pawn.needs.get_need('hunger').value
        stress = pawn.needs.get_need('stress').value
        social = pawn.needs.get_need('social').value
        
        job_name = job.name
        
        # Job-specific utility calculations
        if job_name == "Sleep":
            # Sleep is critical when energy is low
            if energy < 30:
                score += 50.0  # Urgent
            elif energy < 60:
                score += 30.0  # Important
            else:
                score += 10.0  # Nice to have
            
            # Sleep also helps with stress
            score += (stress / 100.0) * 20.0
        
        elif job_name == "Eat":
            # Eat is critical when hunger is high
            if hunger > 70:
                score += 50.0  # Urgent
            elif hunger > 50:
                score += 30.0  # Important
            else:
                score += 10.0  # Can wait
        
        elif job_name == "AttendClass":
            # Students prefer attending class
            if pawn.role == 'student':
                score += 25.0
            
            # Class helps with stress (but students already stressed might skip)
            if stress > 70:
                score -= 10.0  # Might skip if too stressed
            else:
                score += 15.0  # Reduces stress
            
            # World-level class intensity adjustment
            if world and world.class_intensity < 1.0:
                score += 10.0  # More attractive when intensity is reduced
        
        elif job_name == "Study":
            # Studying helps with stress
            if stress > 60:
                score += 25.0
            else:
                score += 15.0
            
            # But consumes energy
            if energy < 40:
                score -= 15.0
        
        elif job_name == "Socialize":
            # Socialize when social need is high
            if social > 70:
                score += 30.0
            elif social > 50:
                score += 20.0
            else:
                score += 5.0
            
            # Also helps with stress
            score += (stress / 100.0) * 15.0
            
            # Social events boost attractiveness
            if world and world.social_event_active:
                score += 20.0
        
        elif job_name == "SkipClass":
            # Skip class if very stressed (students only)
            if pawn.role == 'student':
                if stress > 80:
                    score += 30.0
                elif stress > 60:
                    score += 10.0
                else:
                    score -= 5.0  # Reduce score if not stressed
        
        elif job_name == "Argue":
            # Argue is rare, only when social need is very high
            if social > 85:
                score += 15.0
            else:
                score -= 20.0  # Usually not preferred
        
        # Apply trait modifiers if any
        if hasattr(pawn, 'traits') and pawn.traits:
            # Example trait modifiers (extensible)
            if 'hardworking' in pawn.traits and job_name == "Study":
                score += 20.0
            if 'lazy' in pawn.traits and job_name == "Sleep":
                score += 15.0
            if 'social' in pawn.traits and job_name == "Socialize":
                score += 15.0
            if 'rebellious' in pawn.traits and job_name == "SkipClass":
                score += 10.0
        
        # Job duration efficiency (shorter jobs get slight boost for flexibility)
        efficiency_bonus = (1.0 / (job.duration / 4.0)) * 5.0
        score += efficiency_bonus
        
        # Clamp score to reasonable range
        score = max(0.0, score)
        
        return score
    
    @staticmethod
    def decide_best_job(pawn, world=None):
        """
        Decide the best job for a pawn based on utility scores.
        
        Args:
            pawn: Pawn object
            world: Optional World object for global context
            
        Returns:
            Job instance with highest utility score
        """
        best_job = None
        best_score = -1.0
        best_job_name = None
        
        for job_name in UtilityAI.AVAILABLE_JOBS:
            # Create a temporary instance just to calculate utility
            job_instance = _create_job_instance(job_name)
            if not job_instance:
                continue
            
            score = UtilityAI.calculate_job_utility(pawn, job_instance, world)
            
            if score > best_score:
                best_score = score
                best_job_name = job_name
        
        # Create and return a fresh instance of the best job
        if best_job_name:
            best_job = _create_job_instance(best_job_name)
        
        return best_job
