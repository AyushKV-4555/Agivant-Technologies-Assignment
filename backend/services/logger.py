# Logger records what is happening at each step of the workflow.
# It helps in monitoring, debugging and tracking steps


def log(step, data=None):
    print(f"\n[LOG] {step}")
    if data:
        print(data)