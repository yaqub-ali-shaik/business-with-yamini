"""Yellow delivery/store tee for reel 24 (same method as make_tee_bigg22.py)."""
import os
H0=os.path.dirname(os.path.abspath(__file__)); p=os.path.join(H0,"make_jerseys.py")
J={}; exec(open(p).read().split("for t in TEAMS:")[0].replace("__file__",repr(p)),J)
J["TEAMS"]["blinkit24"]=((.97,.74,.10),(.10,.12,.16)); J["make"]("blinkit24")
