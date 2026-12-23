"""Morning mail for the office."""
from quay.core.scheduler import job
from quay.incidents.store import store as incidents
from quay.notify.mail import MailSender


@job('notify.digest', days='weekdays', at='07:15')
def send_digest():
    open_reports = [incident.summary for incident in incidents.recent(1) if not incident.is_final()]
    return MailSender().send('office', '\n'.join(open_reports) or 'Nothing to report.')
