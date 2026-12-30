"""Locate the first ascending threshold bracket in an archived IDA curve."""

def interval(u,t):
 l=0
 for h in sorted(u):
  if u[h]>=t:
   assert l>0
   return l,h,200*(h-l)/(h+l),l+(h-l)*(t-u[l])/(u[h]-u[l])
  l=h
 raise ValueError('Falta cruce')
