"""Plain mustard tee for the son in reel 22 (same method as make_jerseys.py, no team logo)."""
import os
H0=os.path.dirname(os.path.abspath(__file__)); p=os.path.join(H0,"make_jerseys.py")
J={}; exec(open(p).read().split("for t in TEAMS:")[0].replace("__file__",repr(p)),J)
J["TEAMS"]["plain22"]=((.88,.58,.12),(.10,.13,.22)); J["make"]("plain22")
