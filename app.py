import sys

def greeting(name):
    print(f"Hey {name}")

if __name__ == '__main__':
    if len(sys.argv) < 2:
        print("Please provide a name as an argument.")
    else:
        greeting(sys.argv[1])
