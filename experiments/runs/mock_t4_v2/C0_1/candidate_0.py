def check_expression(exp):
 stack=[]
 pairs={')':'(',']':'[','}':'{'}
 for c in exp:
  if c in '([{': stack.append(c)
  elif not stack or stack.pop()!=pairs[c]: return False
 return not stack
