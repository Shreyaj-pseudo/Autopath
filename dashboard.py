class Dashboard:
    def __init__(self):
        self.title = "AutoPath Dashboard"
        self.data = []

    def display(self):
        print(self.title)
        print("=" * len(self.title))
        for item in self.data:
            print(item)

    def update_data(self, new_data):
        self.data.append(new_data)
        self.display()