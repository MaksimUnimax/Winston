"""Run without a camera or OpenCV using python3 -m unittest -v test_mini."""
import time
import unittest
from mini import aim, Session, IDLE


class ViewTests(unittest.TestCase):
    def test_idle(self):
        for boxes, state in (([], 'lost'), ([(1, 0, 40, 40), (120, 0, 40, 40)], 'many')):
            self.assertEqual(aim(boxes, 320), dict(state=state, deg=0))

    def test_sign(self):
        for x, state in ((0, 'left'), (140, 'center'), (280, 'right')):
            d = aim([(x, 0, 40, 40)], 320)
            self.assertEqual(d['state'], state)
            self.assertLessEqual(abs(d['deg']), 30)

    def test_calibration(self):
        b = [(188, 0, 40, 40)]
        self.assertEqual(aim(b, 320, 10)['deg'], 9)
        self.assertEqual(aim(b, 320, 40)['deg'], 0)

    def test_lost_client(self):
        class Sensor:
            closed = False
            def close(self):
                self.closed = True
        ses = Session('pi')
        camera = ses.camera = Sensor()
        ses.last = time.monotonic() - IDLE - 1
        ses.expire()
        self.assertTrue(camera.closed)
        self.assertIsNone(ses.camera)


if __name__ == '__main__':
    unittest.main()
