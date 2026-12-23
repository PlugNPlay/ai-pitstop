"""Reports about accidents and damage: the rules."""
from quay.core import errors, events, settings, topics
from quay.incidents.store import store


def check_severity(incident):
    limit = settings.number('incidents.max_local_severity')
    if incident.severity > limit:
        raise errors.NeedsAuthority(f'severity {incident.severity} is above {limit}')


def review(incident_id):
    """reported -> under_review. Raises WrongStatus for incidents in any other status."""
    incident = store.get(incident_id)
    if incident.status not in ('reported',):
        raise errors.WrongStatus(f'incident {incident_id} is {incident.status}')
    incident.status = 'under_review'
    store.save(incident)
    events.publish(topics.INCIDENT_TAKEN_UP, incident=incident)
    return incident


def review_many(numbers):
    """The same for several, returns (done, left out with the reason)."""
    done, left_out = [], {}
    for number in numbers:
        try:
            done.append(review(number))
        except errors.QuayError as error:
            left_out[number] = str(error)
    return done, left_out


def close(incident_id):
    """under_review -> closed. Raises WrongStatus for incidents in any other status."""
    incident = store.get(incident_id)
    if incident.status not in ('under_review',):
        raise errors.WrongStatus(f'incident {incident_id} is {incident.status}')
    incident.status = 'closed'
    store.save(incident)
    events.publish(topics.INCIDENT_CLOSED, incident=incident)
    return incident


def close_many(numbers):
    """The same for several, returns (done, left out with the reason)."""
    done, left_out = [], {}
    for number in numbers:
        try:
            done.append(close(number))
        except errors.QuayError as error:
            left_out[number] = str(error)
    return done, left_out


@events.on(topics.SAILING_CANCELLED)
def note_cancellation(sailing, **_):
    return [incident for incident in store.by_sailing_id(sailing.id) if incident.status != 'closed']
