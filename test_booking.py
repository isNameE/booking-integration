import unittest
from booking import Bookings

class Contract(unittest.TestCase):
    def setUp(self):
        self.s=Bookings()
        self.p=dict(request_id='a1',room='ALPHA',day='2027-06-14',hour=10)
    def test_replay(self):
        self.assertEqual(self.s.book(self.p),(201,'booked'))
        self.assertEqual(self.s.book(dict(self.p)),(200,'already_booked'))
    def test_changed_idempotent_key(self):
        self.s.book(self.p)
        self.assertEqual(self.s.book(dict(self.p,hour=11)),(409,'key_conflict'))
    def test_two_requests(self):
        self.s.book(self.p)
        self.assertEqual(self.s.book(dict(self.p,request_id='a2')),(409,'slot_taken'))
        self.assertEqual(self.s.book(dict(self.p,request_id='a2',room='BETA')),(201,'booked'))
    def test_reject_then_retry(self):
        for field,value in [('hour',True),('hour',17),('day','2027-02-29'),('room','GAMMA'),('request_id','BAD ID')]:
            with self.subTest(field=field):
                self.assertEqual(self.s.book(dict(self.p,**{field:value}))[0],400)
        self.assertEqual(self.s.book(self.p)[0],201)
    def test_shape(self):
        for obj in [None,{},[],dict(self.p,extra=1)]:
            self.assertEqual(self.s.book(obj),(400,'invalid_fields'))
