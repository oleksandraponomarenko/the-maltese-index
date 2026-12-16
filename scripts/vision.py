"""Classify image bytes locally with macOS Vision. Return a score or -1 on failure. No files or logging."""
import ctypes as c
P = c.c_void_p
S = c.c_char_p
U = c.c_ulong
v = c.CDLL('/System/Library/Frameworks/Vision.framework/Vision')
o = c.CDLL('/usr/lib/libobjc.A.dylib')
cls = c.CFUNCTYPE(P, S)(('objc_getClass', o))
sel = c.CFUNCTYPE(P, S)(('sel_registerName', o))

def call(x, k, *args, r=P):
    return c.CFUNCTYPE(r, P, P, *[type(y) for y in args])(('objc_msgSend', o))(x, sel(k.encode()), *args)

def alloc(k):
    return call(cls(k.encode()), 'alloc')

def dog(data):
    pool = call(alloc('NSAutoreleasePool'), 'init')
    b = call(cls(b'NSData'), 'dataWithBytes:length:', S(data), U(len(data)))
    h = call(alloc('VNImageRequestHandler'), 'initWithData:options:', P(b), P(call(cls(b'NSDictionary'), 'dictionary')))
    req = call(alloc('VNRecognizeAnimalsRequest'), 'init')
    call(req, 'setUsesCPUOnly:', c.c_bool(True), r=None)
    a = call(cls(b'NSArray'), 'arrayWithObject:', P(req))
    ok = call(h, 'performRequests:error:', P(a), P(), r=c.c_bool)
    res = call(req, 'results')
    score = 0 if ok else -1
    for i in range(call(res, 'count', r=U)):
        labels = call(call(res, 'objectAtIndex:', U(i)), 'labels')
        if call(labels, 'count', r=U):
            y = call(labels, 'objectAtIndex:', U(0))
            if call(call(y, 'identifier'), 'UTF8String', r=S).lower() == b'dog':
                score = max(score, call(y, 'confidence', r=c.c_float))
    for x in [req, h]:
        call(x, 'release', r=None)
    call(pool, 'drain', r=None)
    return score
