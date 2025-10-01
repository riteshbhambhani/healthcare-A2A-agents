import time, threading
from collections import defaultdict
from typing import Dict, Any
class Metrics:
    def __init__(self):
        self.lock=threading.Lock(); self.counters=defaultdict(int); self.timers=defaultdict(list)
    def inc(self, key:str, n:int=1):
        with self.lock: self.counters[key]+=n
    def observe(self, key:str, value:float):
        with self.lock: self.timers[key].append(value)
    def snapshot(self)->Dict[str,Any]:
        with self.lock:
            return {'counters':dict(self.counters),
                    'timers':{k:{'count':len(v),'avg_ms':(sum(v)/len(v))*1000 if v else 0.0} for k,v in self.timers.items()}}
METRICS=Metrics()
class Timer:
    def __init__(self,key:str): self.key=key; self.start=None
    def __enter__(self): self.start=time.time()
    def __exit__(self,*_): METRICS.observe(self.key, time.time()-self.start)
