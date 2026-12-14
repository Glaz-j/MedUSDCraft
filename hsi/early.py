from replay import *
with ThreadPoolExecutor(2) as pool:list(pool.map(one,[*tasks(R/'H0'),*tasks(B/'H0')]))
