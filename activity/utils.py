from .models import ActivityLog

def log_activity(actor, action_type, description, project=None):
    """
    Utility function to construct an activity log entry.
    """
    try:
        return ActivityLog.objects.create(
            actor=actor if (actor and actor.is_authenticated) else None,
            action_type=action_type,
            description=description,
            project=project
        )
    except Exception as e:
        print(f"Error creating activity log: {e}")
        return None
