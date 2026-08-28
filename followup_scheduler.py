def run_followup_sweep(orchestrator, checkpointer, crm):
    for thread_id in crm.active_thread_ids():  # leads not yet booked/lost/escalated
        config = {"configurable": {"thread_id": thread_id}}
        state = orchestrator.get_state(config).values
        hours_idle = hours_since(state["channel_log"][-1].timestamp) if state["channel_log"] else 0

        from nodes.followup import should_follow_up
        if should_follow_up(state, hours_idle):
            orchestrator.invoke(None, config=config)  # resumes graph at the followup node
