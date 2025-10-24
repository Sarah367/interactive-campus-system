# Student Name: Sarah Agnihotri
# Titan Email: komalagn2@csu.fullerton.edu
# Project: CPSC 335 – Interactive Campus Navigation System
# Date: 10/25/2025

import tkinter as tk
from tkinter import ttk, messagebox
import random
import math
from collections import deque

class CampusNavigationSystem:
    def __init__(self, root):
        self.root = root
        self.root.title("Interactive Campus Navigation System")
        self.root.geometry("1200x800")

        # Graphing the data structures to represent the map.
        # nodes are the buildings, edges are pathways between the buildings (or walk ways)
        self.nodes = {} # dictionary to store buildings
        self.edges = {} # dictionary to store paths
        self.node_counter = 0 # counter that helps positions new buildings (increment by one if new building added...)

        # Visualization canvas
        self.node_radius = 20 # size of buildings
        self.colors = {
            "node": "lightblue", # normal building color
            "edge": "black", # path color
            "current-path": "green", # current path
            "closed_path": "red",
            "non-accessible": "orange",
            "open_path": "black",
            #"visited": "yellow"
        }

        # Algorithm state
        self.visited_order = [] # stores order of buildings that are visited (either dfs or bfs)
        self.path = [] # stores final path.
        self.current_algorithm = None # tracks the algo (dfs or bfs) that's running at the moment

        self.dragging_node = None # track if user is dragging a building
        self.drag_offset_x = 0
        self.drag_offset_y = 0
        # Create GUI 
        self.create_gui()

    def create_gui(self):
        main_frame = ttk.Frame(self.root)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # Left panel for controls...
        left_container = ttk.Frame(main_frame)
        left_container.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 10))

        scroll_frame = ttk.Frame(left_container)
        scroll_frame.pack(fill=tk.BOTH, expand=True)

        scrollbar = ttk.Scrollbar(scroll_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        canvas = tk.Canvas(scroll_frame, yscrollcommand=scrollbar.set, width=300, height=700)
        canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.config(command=canvas.yview)

        left_panel = ttk.Frame(canvas)
        canvas.create_window((0,0), window = left_panel, anchor="nw")

        def configure_scroll_region(event):
            canvas.configure(scrollregion=canvas.bbox("all"))

        left_panel.bind("<Configure>", configure_scroll_region)

        def on_mousewheel(event):
            canvas.yview_scroll(int(-1*(event.delta/120)), "units")
        
        canvas.bind("<MouseWheel>", on_mousewheel)
        # Canvas
        self.canvas = tk.Canvas(main_frame, bg = "white", width = 800, height = 700)
        self.canvas.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

        # bind mouse.. handles building movement
        self.canvas.bind("<ButtonPress-1>", self.start_drag)
        self.canvas.bind("<B1-Motion>", self.drag_node)
        self.canvas.bind("<ButtonRelease-1>", self.stop_drag)

        # Node creation for adding new buildings
        node_frame = ttk.LabelFrame(left_panel, text="Building Creation")
        node_frame.pack(fill=tk.X, pady=(0,10))

        # Node name input field (building name)
        ttk.Label(node_frame, text="Building Name:").pack(anchor=tk.W)
        self.node_name_var = tk.StringVar() # this justs stores name of building
        ttk.Entry(node_frame, textvariable = self.node_name_var).pack(fill=tk.X, pady=(0,5))
        # Add node button (add building BUTTON)
        ttk.Button(node_frame, text="Adding Building", command=self.add_node).pack(fill=tk.X)

        # Edge creation frame (path creation) between buildings
        edge_frame = ttk.LabelFrame(left_panel, text="Path Creation")
        edge_frame.pack(fill=tk.X, pady=(0,10))

        # dropdown to select a "Start Building" (where the user is starting their journey from)
        ttk.Label(edge_frame, text="Start Building:").pack(anchor=tk.W)
        self.start_node_var = tk.StringVar()
        self.start_node_combo = ttk.Combobox(edge_frame, textvariable=self.start_node_var, state="readonly")
        self.start_node_combo.pack(fill=tk.X, pady=(0,5))

        # Dropdown to select an "Ending building" (where the user wants to go...)
        ttk.Label(edge_frame, text="End Building:").pack(anchor=tk.W)
        self.end_node_var = tk.StringVar()
        self.end_node_combo = ttk.Combobox(edge_frame, textvariable=self.end_node_var, state="readonly")
        self.end_node_combo.pack(fill=tk.X, pady=(0,5))

        # Add edge button (distance and time)
        props_frame = ttk.Frame(edge_frame)
        props_frame.pack(fill=tk.X, pady=(0,5))

        ttk.Label(props_frame, text="Distance:").grid(row=0, column=0, sticky=tk.W)
        self.distance_var = tk.StringVar(value = "1")
        ttk.Entry(props_frame, textvariable=self.distance_var, width=8).grid(row=0, column=1, padx=(5,10))

        ttk.Label(props_frame, text="Time:").grid(row=0, column=2, sticky=tk.W)
        self.time_var = tk.StringVar(value="1")
        ttk.Entry(props_frame, textvariable=self.time_var, width=8).grid(row=0,column=3, padx=(5,0))
        # Is it accessible? (will show up as a checkbox)
        # User clicks on checkbox for accessibility.
        self.accessibility_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(edge_frame, text="Accessible", variable=self.accessibility_var).pack(anchor=tk.W)

        # Important button... creates the path between the start and ending buildings (start node and end node)
        ttk.Button(edge_frame, text="Connect Buildings", command=self.add_edge).pack(fill=tk.X)

        # Path closure...
        closure_frame = ttk.LabelFrame(left_panel, text = "Path Management")
        closure_frame.pack(fill=tk.X, pady=(0,10))
        # User can select what path they want to toggle.
        ttk.Label(closure_frame, text="Select Path to Toggle:").pack(anchor=tk.W)

        path_select_frame = ttk.Frame(closure_frame)
        path_select_frame.pack(fill=tk.X, pady=(0,5))

        # dropdwon for "Start building" of path to be closed or open.
        self.closure_start_var = tk.StringVar()
        self.closure_start_combo = ttk.Combobox(path_select_frame, textvariable=self.closure_start_var, state = "readonly", width=15)
        self.closure_start_combo.pack(side=tk.LEFT, padx=(0,5))

        ttk.Label(path_select_frame, text="to").pack(side=tk.LEFT)

        # Dropdown for "End building" of path to be closed or open.
        self.closure_end_var = tk.StringVar()
        self.closure_end_combo = ttk.Combobox(path_select_frame, textvariable=self.closure_end_var, state = "readonly", width=15)
        self.closure_end_combo.pack(side=tk.LEFT, padx=(5,0))

        # Button to toggle the status of the path (closed)
        ttk.Button(closure_frame, text="Toggle Path Closure", command=self.toggle_path_closure).pack(fill=tk.X)

        # frame for running bfs and dfs
        algo_frame = ttk.LabelFrame(left_panel, text="Path Finding")
        algo_frame.pack(fill=tk.X, pady=(0,10))

        # start building selection...
        ttk.Label(algo_frame, text="Start Building:").pack(anchor=tk.W)
        self.start_path_var = tk.StringVar()
        self.start_path_combo = ttk.Combobox(algo_frame, textvariable=self.start_path_var, state="readonly")
        self.start_path_combo.pack(fill=tk.X, pady=(0,5))

        # Destination building dropdown
        ttk.Label(algo_frame, text="Destination Building:").pack(anchor=tk.W)
        self.dest_path_var = tk.StringVar()
        self.dest_path_combo = ttk.Combobox(algo_frame, textvariable=self.dest_path_var, state="readonly")
        self.dest_path_combo.pack(fill=tk.X, pady=(0,5))

        #Accessiblity checkbox (when clicked, will only use the accessible paths)
        self.accessible_only_var = tk.BooleanVar(value=False)
        ttk.Checkbutton(algo_frame, text="Accessible Only", variable=self.accessible_only_var).pack(anchor=tk.W)

        # Buttons to run dfs and bfs...
        button_frame = ttk.Frame(algo_frame)
        button_frame.pack(fill=tk.X, pady=5)

        ttk.Button(button_frame, text="BFS", command=self.run_bfs).pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0,5))
        ttk.Button(button_frame, text="DFS", command=self.run_dfs).pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(5,0))

        # Display the results
        # self.results_text = tk.Text(algo_frame, height=7.5, width=30)
        # self.results_text.pack(fill=tk.X, pady=(5,0))

        # Control buttons
        control_frame = ttk.LabelFrame(left_panel, text="Controls")
        control_frame.pack(fill=tk.X, pady=(0,10))

        ttk.Button(control_frame, text="Randomize Weights", command=self.randomize_weights).pack(fill=tk.X, pady=(0,5))
        ttk.Button(control_frame, text="Clear Visualization", command=self.clear_visualization).pack(fill=tk.X, pady=(0,5))
        ttk.Button(control_frame, text="Reset Graph", command=self.reset_graph).pack(fill=tk.X)

        # Status display
        self.status_var = tk.StringVar(value = "Ready - Add buildings to begin...")
        status_label = ttk.Label(left_panel, textvariable=self.status_var, relief = tk.SUNKEN)
        status_label.pack(fill=tk.X, side=tk.BOTTOM, pady=(10,0))

        # Update the combo boxes
        self.update_combo_boxes()
        #show results
        self.results_window = None
    def show_results_window(self, results_text):
        if self.results_window and self.results_window.winfo_exists():
            self.results_window.destroy()

        self.results_window = tk.Toplevel(self.root)
        self.results_window.title("Path Finding Results")
        self.results_window.geometry("400x300")
        self.results_window.transient(self.root) # stays on top of window..

        # make window resizable
        self.results_window.minsize(300,200)

        # create frame for text area 
        results_frame = ttk.Frame(self.results_window)
        results_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # title
        title_label = ttk.Label(results_frame, text="Algorithm Results", font=("Arial", 12, "bold"))
        title_label.pack(pady=(0,10))

        # create text widget with a scrollbar
        text_frame = ttk.Frame(results_frame)
        text_frame.pack(fill=tk.BOTH, expand=True)

        results_text_widget = tk.Text(text_frame, wrap=tk.WORD, font=("Arial", 10))
        results_text_widget.insert(1.0, results_text)
        results_text_widget.config(state=tk.DISABLED) # make read-only

        text_scrollbar = ttk.Scrollbar(text_frame, orient=tk.VERTICAL, command=results_text_widget.yview)
        results_text_widget.configure(yscrollcommand=text_scrollbar.set)

        results_text_widget.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        text_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        # close button
        close_button = ttk.Button(results_frame, text="Close", command=self.results_window.destroy)
        close_button.pack(pady=(10,0))

        self.results_window.focus_set()

    def update_combo_boxes(self):
        node_names = list(self.nodes.keys())
        self.start_node_combo['values'] = node_names
        self.end_node_combo['values'] = node_names
        self.start_path_combo['values'] = node_names
        self.dest_path_combo['values'] = node_names
        self.closure_start_combo['values'] = node_names
        self.closure_end_combo['values'] = node_names

    def add_node(self):
        name = self.node_name_var.get().strip()

        if not name: 
            messagebox.showerror("Error", "Please enter a building name.")
            return

        if name in self.nodes:
            messagebox.showerror("Error", f"Building '{name}' already exists.")
            return

        # Place the node at a default place, can be moved later by user
        self.nodes[name] = (100 + self.node_counter * 50, 100 + self.node_counter * 50)
        self.node_counter += 1

        # Initialize the edges
        self.edges[name] = {}

        # update UI
        self.update_combo_boxes()
        self.draw_graph()
        self.node_name_var.set("")
        self.status_var.set(f"Added building: {name}")

    def start_drag(self, event):
        # start dragging if clicked on a node
        for node, (x,y) in self.nodes.items():
            distance = math.sqrt((x - event.x)**2 + (y - event.y)**2)
            if distance <= self.node_radius:
                self.dragging_node = node
                self.drag_offset_x = x - event.x
                self.drag_offset_y = y - event.y
                break
    def drag_node(self, event):
        # update position of the node as the user moves their mouse...
        if self.dragging_node:
            new_x = event.x + self.drag_offset_x
            new_y = event.y + self.drag_offset_y
            self.nodes[self.dragging_node] = (new_x, new_y)
            self.draw_graph()
    def stop_drag(self, event):
        # stop dragging once the mouse is released
        if self.dragging_node:
            self_status_var.set(f"Moved building: {self.dragging_node}")
            self.dragging_node = None

    # implement add_edge here... 
    def add_edge(self):
        start = self.start_node_var.get()
        end = self.end_node_var.get()

        if not start or not end:
            messagebox.showerror("Error", "Please select both start and end buildings.")
            return

        if start == end:
            messagebox.showerror("Error", "Start and end buildings cannot be the same.")
            return

        # validate text inputs for distance and time
        try:
            distance = float(self.distance_var.get())
            time = float(self.time_var.get())

            if distance <= 0 or time <= 0:
                raise ValueError("Values must be positive.")
        except ValueError:
            messagebox.showerror("Error", "Please enter valid positive numbers for distance and time.")
            return

        accessibility = self.accessibility_var.get()

        # add edge in both directions (undirected graph)
        self.edges[start][end] = (distance, time, accessibility, False)
        self.edges[end][start] = (distance, time, accessibility, False)

        # update UI
        self.draw_graph()
        self.status_var.set(f"Connected {start} to {end}")

    def toggle_path_closure(self):
        start = self.closure_start_var.get()
        end = self.closure_end_var.get()

        if not start or not end:
            messagebox.showerror("Error", "Please select both start and end buildings for the path.")
            return

        if start == end:
            messagebox.showerror("Error", "Start and end buildings cannot be the same.")
            return

        if start not in self.nodes or end not in self.nodes:
            messagebox.showerror("Error", f"No path exists between {start} and {end}.")
            return

        distance, time, accessibility, closed = self.edges[start][end]
        new_closed = not closed

        # update both directions...
        self.edges[start][end] = (distance, time, accessibility, new_closed)
        self.edges[end][start] = (distance, time, accessibility, new_closed)

        status = "closed" if new_closed else "opened"
        self.status_var.set(f"Path between {start} and {end} is now {status}.")
        self.draw_graph()
    
    def draw_graph(self):
        self.canvas.delete("all")

        # Draw the edges (paths)...
        for start_node, neighbors in self.edges.items():
            if start_node not in self.nodes:
                continue
            
            start_x, start_y = self.nodes[start_node]

            for end_node, (distance, time, accessibility, closed) in neighbors.items():
                if end_node not in self.nodes:
                    continue

                end_x, end_y = self.nodes[end_node]

                # Determine edge color based on status
                if closed:
                    color = self.colors["closed_path"]
                elif not accessibility:
                    color = self.colors["non-accessible"]
                else:
                    color = self.colors["edge"]

                # Draw the edge...
                self.canvas.create_line(
                    start_x, start_y, end_x, end_y,
                    fill = color, width=2, tags="edge"
                )

                # calculte midpoint 
                mid_x = (start_x + end_x) / 2
                mid_y = (start_y + end_y) / 2

                # draw edge label...
                self.canvas.create_text(
                    mid_x, mid_y,
                    text=f"{distance: .1f}m/{time:.1f}min",
                    fill = color, font=("Arial", 8)
                )

        # draw nodes
        for node, (x,y) in self.nodes.items():
            # see if node is in current path or visited
            if node in self.path:
                fill_color = self.colors["current-path"]
            else:
                fill_color = self.colors["node"]

         
            # draw the node (building)
            self.canvas.create_oval(
                x - self.node_radius, y-self.node_radius,
                x + self.node_radius, y + self.node_radius,
                fill=fill_color, outline="black", width=2, tags="node"
            )

            # draw the node label (building name)
            self.canvas.create_text(
                x, y, text=node, font=("Arial", 8), tags="node_label"
            )
    
    def randomize_weights(self):
        if not self.edges:
            messagebox.showwarning("Warning", "No paths to randomize.")
            return
        
        for start_node, neighbors in self.edges.items():
            for end_node in neighbors:
                # random distance and time; keep them proportional
                old_distance, old_time, accessibility, closed = neighbors[end_node]

                # random factor between 0.5 and 2.0
                factor = random.uniform(0.5, 2.0)
                new_distance = max(0.1, round(old_distance * factor, 1))
                new_time = max(0.1, round(old_time * factor, 1))

                # update both directions...
                self.edges[start_node][end_node] = (new_distance, new_time, accessibility, closed)
                self.edges[end_node][start_node] = (new_distance, new_time, accessibility, closed)
        
        self.draw_graph()
        self.status_var.set("Randomized path weights.")

    def clear_visualization(self):
        self.visited_order = []
        self.path = []
        self.draw_graph()
        self.status_var.set("Cleared visualization.")

    def reset_graph(self):
        self.nodes = {}
        self.edges = {}
        self.node_counter = 0
        self.visited_order = []
        self.path = []
        self.update_combo_boxes()
        self.draw_graph()
        self.status_var.set("Reset graph to initial state.")

    def run_bfs(self):
        self.current_algorithm = "BFS"
        self.find_path(self.bfs)

    def run_dfs(self):
        self.current_algorithm = "DFS"
        self.find_path(self.dfs)

    def find_path(self, algorithm_func):
        start = self.start_path_var.get()
        goal = self.dest_path_var.get()

        if not start or not goal:
            messagebox.showerror("Error", "Please select both start and destination buildings.")
            return

        if start == goal:
            messagebox.showerror("Error", "Start and destination buildings cannot be the same.")
            return

        if start not in self.nodes or goal not in self.nodes:
            messagebox.showerror("Error", "Selected buildings do not exist.")
            return

        # clear previous visualization
        self.visited_order = []
        self.path = []

        # run algo...
        path_found, path, visited = algorithm_func(start, goal)

        # update visualization data
        self.visited_order = visited
        self.path = path if path_found else []
        self.draw_graph()

        # display the results...
        results_text = ""
        if path_found:
            results_text += f"{self.current_algorithm} Path Found:\n\n"
            results_text += f"Path: {' -> '.join(path)}\n\n"
            results_text += f"Path length: {len(path)-1} edges\n"
            results_text += f"Traversal Order: {', '.join(visited)}\n\n"

            # calculate total distance and time...
            total_distance = 0
            total_time = 0
            for i in range(len(path)-1):
                if path[i] in self.edges and path[i+1] in self.edges[path[i]]:
                    distance, time, _, _ = self.edges[path[i]][path[i+1]]
                    total_distance += distance
                    total_time += time

            results_text += f"Total Distance: {total_distance:.1f} m\n"
            results_text += f"Total Time: {total_time:.1f} min\n"

            self.status_var.set(f"{self.current_algorithm} path found.")
        else:
            results_text += f"No path found using {self.current_algorithm} from {start} to {goal}.\n"
            results_text += f"Traversal Order: {', '.join(visited)}\n\n"
            self.status_var.set(f"No path found using {self.current_algorithm}.")
        self.show_results_window(results_text)

    def bfs(self, start, goal):
        visited = []
        queue = deque([(start, [start])])

        while queue:
            current,path = queue.popleft()

            if current == goal:
                return True, path, visited

            if current not in visited:
                visited.append(current)

                # get neighbors
                neighbors = []
                if current in self.edges:
                    for neighbor, (distance, time, accessibility, closed) in self.edges[current].items():
                        if closed: # skip closed paths
                            continue
                        if self.accessible_only_var.get() and not accessibility: # skip non-accessible paths
                            continue
                        neighbors.append(neighbor)

                # add neighbors to queue in alphabetical order for consistency...
                for neighbor in sorted(neighbors):
                    if neighbor not in visited:
                        queue.append((neighbor, path + [neighbor]))
        return False, [], visited
    
    def dfs(self, start, goal):
        visited = []
        stack = [(start, [start])]

        while stack:
            current, path = stack.pop()

            if current == goal:
                return True, path, visited

            if current not in visited:
                visited.append(current)

                # get neighbors...
                neighbors = []
                if current in self.edges:
                    for neighbor, (distance, time, accessibility, closed) in self.edges[current].items():
                        # skip closed paths
                        if closed:
                            continue
                        # skip non-accessible paths if checkbox is selected
                        if self.accessible_only_var.get() and not accessibility:
                            continue

                        neighbors.append(neighbor)

                        # add neighbors to stack in reverse alphabetical order for consistency...
                for neighbor in sorted(neighbors, reverse=True):
                    if neighbor not in visited:
                        stack.append((neighbor, path + [neighbor]))
        return False, [], visited

def main():
    root = tk.Tk()
    app = CampusNavigationSystem(root)
    root.mainloop()

if __name__ == "__main__":
    main()