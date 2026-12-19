import unittest
from night_gpu import inspect_table

HEADER = '| Processes: |\n| GPU GI CI PID Type Process name |\n|========|\n'
GUI = r'| 0 N/A N/A 10916 C+G ...\Microsoft\Edge\Application\msedge.exe N/A |'
class GPU(unittest.TestCase):
    def test_wddm(self):
        b,g=inspect_table(HEADER+GUI+'\n| 0 N/A N/A 123 G explorer.exe N/A |')
        self.assertEqual((len(b),len(g)),(0,2))

    def test_compute(self):
        for kind,name in [('C','worker.exe'),('C+G','python.exe'),('M+C','work.exe')]:
            b,g=inspect_table(HEADER+GUI+f'\n| 0 N/A N/A 123 {kind} {name} N/A |')
            self.assertEqual((len(b),len(g)),(1,1))

    def test_pid(self):
        self.assertTrue(inspect_table(HEADER+GUI,{'10916'})[0])

    def test_invalid(self):
        for data in ('query failed','Processes: unknown',HEADER+'| 0 broken |'):
            with self.assertRaises(ValueError):
                inspect_table(data)

    def test_idle(self):
        self.assertEqual(inspect_table(HEADER+'| No running processes found |'),([],[]))
