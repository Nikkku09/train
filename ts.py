import random
import tkinter as tk

class Train:
    def __init__(self, canvas, start_x, start_y, color, direction, name):
        self.canvas = canvas
        self.name = name
        self.width = 20
        self.height = 20
        self.x = start_x
        self.y = start_y
        self.color = color
        self.direction = direction  # +1 = move right, -1 = move left
        # Create a rectangle to represent the train on the canvas
        self.id = canvas.create_rectangle(self.x, self.y, 
                                          self.x+self.width, self.y+self.height, fill=color)
        self.wait_timer = random.randint(20, 100)  # time to wait at station before requesting to move
        self.request = False  # True when train wants to enter track
        self.moving = False   # True when train is currently on the track

    def update(self):
        """Update train state each tick: move if allowed, or count down wait timer."""
        if self.moving:
            # Move the train a bit along the x-axis
            step = 5 * self.direction
            self.canvas.move(self.id, step, 0)
            self.x += step
            # Check if train reached the opposite station (threshold positions)
            if self.direction == 1 and self.x >= 420:
                # Right-moving train reached Station B
                self.stop_at_station(440)
            elif self.direction == -1 and self.x <= 80:
                # Left-moving train reached Station A
                self.stop_at_station(80)
        else:
            # If waiting at a station, decrement the wait timer
            if self.wait_timer > 0:
                self.wait_timer -= 1
            else:
                # Timer expired -> request entry onto track
                self.request = True

    def stop_at_station(self, stop_x):
        """Align train exactly at station and reset state."""
        # Snap train to station position
        self.canvas.coords(self.id, stop_x, self.y, stop_x + self.width, self.y + self.height)
        self.x = stop_x
        self.moving = False
        self.request = False
        # Reverse direction for next trip and set a new wait time
        self.direction *= -1
        self.wait_timer = random.randint(20, 100)

class Simulator:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Train Station Simulation")
        self.canvas = tk.Canvas(self.root, width=600, height=300)
        self.canvas.pack()
        # Draw the track and stations
        self.canvas.create_line(80+10, 110, 440+10, 110, width=4, fill='gray')
        self.canvas.create_rectangle(30, 90, 80, 140, fill='lightblue')
        self.canvas.create_text(55, 130, text="Station A")
        self.canvas.create_rectangle(440, 90, 490, 140, fill='lightblue')
        self.canvas.create_text(465, 130, text="Station B")
        # Draw signal lights (circles) at each station
        # Initially both are red (no train moving)
        self.left_signal = self.canvas.create_oval(70, 50, 90, 70, fill='red')
        self.right_signal = self.canvas.create_oval(430, 50, 450, 70, fill='red')
        
        # Create two trains at opposite ends
        self.trains = [
            Train(self.canvas, 80, 100, 'red', 1, "Train A"),   # At Station A, heading right
            Train(self.canvas, 440, 100, 'blue', -1, "Train B") # At Station B, heading left
        ]
        self.track_busy = False   # Is the main track currently occupied?
        self.priority = 0         # Used to alternate which train gets to move
        self.simulation_step()
        self.root.mainloop()
    
    def simulation_step(self):
        # Update each train
        for train in self.trains:
            train.update()
        
        # Check if any train is currently moving on the track
        moving_trains = [t for t in self.trains if t.moving]
        if moving_trains:
            self.track_busy = True
        else:
            self.track_busy = False
        
        # If track is free, decide if a waiting train can go
        if not self.track_busy:
            # Find all trains that are requesting to enter the track
            requested = [t for t in self.trains if t.request]
            if requested:
                # Alternate priority among trains
                self.priority = (self.priority + 1) % len(self.trains)
                train_to_go = requested[self.priority % len(requested)]
                # Reset other trains' requests so they wait again
                for t in requested:
                    if t != train_to_go:
                        t.request = False
                        t.wait_timer = random.randint(20, 100)
                # Allow the chosen train to move onto the track
                train_to_go.moving = True
                train_to_go.request = False
                self.track_busy = True
                # Update signals: green for the side that is moving
                if train_to_go.direction == 1:
                    # Train from A -> B, so left signal green
                    self.canvas.itemconfig(self.left_signal, fill='green')
                    self.canvas.itemconfig(self.right_signal, fill='red')
                else:
                    # Train from B -> A, so right signal green
                    self.canvas.itemconfig(self.left_signal, fill='red')
                    self.canvas.itemconfig(self.right_signal, fill='green')
                print(f"AI: {train_to_go.name} is allowed to move.")
        
        # If no train is moving, set both signals to red
        if not any(t.moving for t in self.trains):
            self.canvas.itemconfig(self.left_signal, fill='red')
            self.canvas.itemconfig(self.right_signal, fill='red')
        
        # Schedule the next update
        self.root.after(100, self.simulation_step)

# To run the simulation, create a Simulator instance (not run here)
# sim = Simulator()
if __name__ == "__main__":
    sim = Simulator()
