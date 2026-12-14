import ctypes as ct
from infer import generate
class Counters(ct.Structure):
    _fields_=[('cb',ct.c_uint32),('faults',ct.c_uint32)]+[(n,ct.c_size_t) for n in 'peak rss q1 q2 q3 q4 page peakpage private'.split()]
def memory():
    c=Counters();c.cb=ct.sizeof(c)
    assert ct.windll.psapi.GetProcessMemoryInfo(ct.c_void_p(-1),ct.byref(c),c.cb)
    return {n:round(getattr(c,n)/1048576,2) for n in ['peak','rss','private']}
print('loaded',memory())
for lang in ['zh','en']:
    generate('tea',lang=lang,length=18)
    print(lang,memory())

