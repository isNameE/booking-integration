"""Reference behavior of POST /bookings, not a network service."""
from datetime import date
import re

class Bookings:
    def __init__(self):
        self.ids = {}
        self.slots = set()

    def book(self, data):
        if not isinstance(data, dict) or set(data) != {'request_id','room','day','hour'}:
            return 400, 'invalid_fields'
        rid, room, day, hour = (data[k] for k in ('request_id','room','day','hour'))
        if not isinstance(rid,str) or not re.fullmatch(r'[A-Za-z0-9-]{1,48}',rid):
            return 400,'invalid_request_id'
        if not isinstance(room,str) or room not in ('ALPHA','BETA'):
            return 400,'unknown_room'
        if not isinstance(day,str):
            return 400,'invalid_day'
        try:
            if date.fromisoformat(day).isoformat()!=day:
                raise ValueError()
        except ValueError:
            return 400,'invalid_day'
        if type(hour) is not int or not 9<=hour<17:
            return 400,'invalid_hour'
        slot=(room,day,hour)
        if rid in self.ids:
            return (200,'already_booked') if self.ids[rid]==slot else (409,'key_conflict')
        if slot in self.slots:
            return 409,'slot_taken'
        self.ids[rid]=slot
        self.slots.add(slot)
        return 201,'booked'

if __name__ == '__main__':
    import json
    from pathlib import Path
    service = Bookings()
    for item in json.loads(Path(__file__).with_name('scenario.json').read_text()):
        print(item['request_id'], *service.book(item))
