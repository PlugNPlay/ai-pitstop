"""Crew members and their duty: the rules."""
from quay.core import errors, events, settings, topics
from quay.crews.store import store


def check_hours(crew_member):
    limit = settings.number('crews.max_weekly_hours')
    if crew_member.hours_this_week > limit:
        raise errors.TooManyHours(f'hours_this_week {crew_member.hours_this_week} is above {limit}')


def sign_on(crew_member_id):
    """available -> on_duty. Raises WrongStatus for crews in any other status."""
    crew_member = store.get(crew_member_id)
    if crew_member.status not in ('available',):
        raise errors.WrongStatus(f'crew_member {crew_member_id} is {crew_member.status}')
    crew_member.status = 'on_duty'
    store.save(crew_member)
    events.publish(topics.CREW_MEMBER_SIGNED_ON, crew_member=crew_member)
    return crew_member


def sign_on_many(numbers):
    """The same for several, returns (done, left out with the reason)."""
    done, left_out = [], {}
    for number in numbers:
        try:
            done.append(sign_on(number))
        except errors.QuayError as error:
            left_out[number] = str(error)
    return done, left_out


def sign_off(crew_member_id):
    """on_duty -> resting. Raises WrongStatus for crews in any other status."""
    crew_member = store.get(crew_member_id)
    if crew_member.status not in ('on_duty',):
        raise errors.WrongStatus(f'crew_member {crew_member_id} is {crew_member.status}')
    crew_member.status = 'resting'
    store.save(crew_member)
    events.publish(topics.CREW_MEMBER_SIGNED_OFF, crew_member=crew_member)
    return crew_member


def sign_off_many(numbers):
    """The same for several, returns (done, left out with the reason)."""
    done, left_out = [], {}
    for number in numbers:
        try:
            done.append(sign_off(number))
        except errors.QuayError as error:
            left_out[number] = str(error)
    return done, left_out


def release(crew_member_id):
    """resting -> available. Raises WrongStatus for crews in any other status."""
    crew_member = store.get(crew_member_id)
    if crew_member.status not in ('resting',):
        raise errors.WrongStatus(f'crew_member {crew_member_id} is {crew_member.status}')
    crew_member.status = 'available'
    store.save(crew_member)
    events.publish(topics.CREW_MEMBER_RELEASED, crew_member=crew_member)
    return crew_member


def release_many(numbers):
    """The same for several, returns (done, left out with the reason)."""
    done, left_out = [], {}
    for number in numbers:
        try:
            done.append(release(number))
        except errors.QuayError as error:
            left_out[number] = str(error)
    return done, left_out
