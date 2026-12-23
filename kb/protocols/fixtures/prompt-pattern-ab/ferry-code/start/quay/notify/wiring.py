"""Which message goes out after which event."""
from quay.core import events, topics
from quay.notify import mail, push, sms

events.connect({
    topics.BOOKING_CONFIRMED: [mail.send_confirmation],
    topics.BOOKING_CANCELLED: [mail.send_cancellation],
    topics.REFUND_PAID: [mail.send_refund_note],
    topics.SAILING_CANCELLED: [sms.warn_sailing_cancelled],
    topics.SAILING_DEPARTED: [sms.tell_departure],
    topics.PASSENGER_BOARDED: [push.ask_for_review],
})
