import numpy as np

def newton_raphson(f, df, x0):

    x = x0
    it = 0
    while(it <= 100):

        if df(x) == 0:
            print("Not Applicable")
            return None

        x1 = x - f(x)/df(x)

        if abs(x1-x)<1e-6:
            return x1

        x = x1
        it = it+1

    return x

def f(x):
    return x**3-x-1

def df(x):
    return 3*x**2-1

print(newton_raphson(f,df,1))
