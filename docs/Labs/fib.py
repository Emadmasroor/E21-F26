# the yield keyword makes a function act like a collection!

def fib():

    x0 = 1
    x1 = 1

    yield x0
    yield x1

    while True:
        xnew = x0 + x1
        x0 = x1
        x1 = xnew
        yield xnew

def main():

    for num in fib():
        print(num)

        if num > 100000:
            break

main()
