import unittest
from peer_network import exercise, SCHEDULE
class FakeCDP:
 def __init__(self):self.actions=[];self.detached=False
 async def send(self,name,args):self.actions.append((name,args))
 async def detach(self):self.detached=True
class PeerNetwork(unittest.IsolatedAsyncioTestCase):
 async def test_only_real_cdp_transport_and_restore(self):
  c=FakeCDP()
  async def nowait(_):pass
  out=await exercise(c,nowait)
  self.assertEqual(len(out['events']),len(SCHEDULE));self.assertTrue(c.detached)
  self.assertEqual([x[1]['offline'] for x in c.actions].count(True),1)
  self.assertEqual(c.actions[-1][1],dict(offline=False,latency=0,downloadThroughput=-1,uploadThroughput=-1))
  self.assertEqual(set(x[0] for x in c.actions),{'Network.emulateNetworkConditions'})
 async def test_failure_does_not_leave_peer_offline(self):
  c=FakeCDP()
  async def fail(_):raise RuntimeError('interrupted')
  with self.assertRaises(RuntimeError):await exercise(c,fail)
  self.assertTrue(c.detached);self.assertFalse(c.actions[-1][1]['offline']);self.assertEqual(c.actions[-1][1]['latency'],0)
