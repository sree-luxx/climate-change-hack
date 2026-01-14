def update_storage(storage, stp_id, incoming, outgoing, max_cap):
    storage[stp_id] += incoming - outgoing
    overflow = max(0, storage[stp_id] - max_cap)
    storage[stp_id] = min(storage[stp_id], max_cap)
    return overflow
