import tkinter as tk
from tkinter import ttk
from collections import deque, defaultdict
from datetime import datetime


BASE_TIME = 2          
PER_HOP_TIME = 2      
TRANSFER_TIME = 4      
BASE_FARE = 16         
PER_STATION_FARE = 2   


LINE_COLORS = {
    "MRT_Blue": "#1E5AA8",
    "MRT_Blue_Branch": "#1C64F2",
    "BTS_Sukhumvit": "#9CCB3B",
    "BTS_Silom": "#007C69",
    "MRT_Yellow": "#FFD300",
    "Airport_Rail_Link": "#8E1537",
    "SRT_Red": "#D32F2F",
    "MRT_Pink": "#E45BA4",
    "MRT_Purple": "#7E3F98",
}


# Additional utility functions for enhanced functionality
def format_time(minutes):
    """Convert minutes to hours and minutes format"""
    hours = int(minutes // 60)
    mins = int(minutes % 60)
    if hours > 0:
        return f"{hours}h {mins}m"
    return f"{mins}m"

def get_line_display_name(line_code):
    """Get user-friendly display name for line codes"""
    line_names = {
        "MRT_Blue": "MRT Blue Line",
        "MRT_Blue_Branch": "MRT Blue Line (Extension)",
        "BTS_Sukhumvit": "BTS Sukhumvit Line",
        "BTS_Silom": "BTS Silom Line", 
        "MRT_Yellow": "MRT Yellow Line",
        "Airport_Rail_Link": "Airport Rail Link",
        "SRT_Red": "SRT Red Line",
        "MRT_Pink": "MRT Pink Line",
        "MRT_Purple": "MRT Purple Line"
    }
    return line_names.get(line_code, line_code)

def calculate_walking_time(distance_km):
    """Calculate walking time based on distance (assuming 5 km/h walking speed)"""
    return (distance_km / 5.0) * 60  # minutes


def ask_user_type():
    """
    Dialog to choose user type. Wrapped in try/except so failure falls back to default.
    """
    try:
        root = tk.Tk()
        root.withdraw()

        dlg = tk.Toplevel()
        dlg.title("User Type")
        dlg.resizable(False, False)
        dlg.grab_set()
        lbl = tk.Label(dlg, text="Please choose your user type:", font=("Arial", 12))
        lbl.pack(padx=20, pady=(12, 8))

        result = {"mult": 1.0, "label": "Adult"}

        def choose_student():
            try:
                result["mult"] = 0.9
                result["label"] = "Student"
                dlg.destroy()
            except Exception as e:
                print("choose_student error:", e)

        def choose_adult():
            try:
                result["mult"] = 1.0
                result["label"] = "Adult"
                dlg.destroy()
            except Exception as e:
                print("choose_adult error:", e)

        def choose_elder():
            try:
                result["mult"] = 0.5
                result["label"] = "Elder"
                dlg.destroy()
            except Exception as e:
                print("choose_elder error:", e)

        btn_frame = tk.Frame(dlg)
        btn_frame.pack(pady=(0, 12))
        tk.Button(btn_frame, text="Student (90%)", width=14, command=choose_student).pack(side="left", padx=6)
        tk.Button(btn_frame, text="Adult (100%)", width=14, command=choose_adult).pack(side="left", padx=6)
        tk.Button(btn_frame, text="Elder (50%)", width=14, command=choose_elder).pack(side="left", padx=6)

        dlg.update_idletasks()
        w = dlg.winfo_width(); h = dlg.winfo_height()
        ws = dlg.winfo_screenwidth(); hs = dlg.winfo_screenheight()
        dlg.geometry(f"+{(ws-w)//2}+{(hs-h)//2}")

        root.wait_window(dlg)
        root.destroy()
        return result["mult"], result["label"]
    except Exception as e:
        print("ask_user_type fallback due to error:", e)
        return 1.0, "Adult"


# --- introduce a small inheritance: BaseCalculator builds lines/graph --- #
class BaseCalculator:
    def __init__(self):
        # same lines as before
        self.lines = {
            "MRT_Blue": [
                "Tha Phra","Charan 13","Fai Chai","Bang Khun Non","Bang Yi Khan","Sirindhorn","Bang Phlat","Bang O",
                "Bang Pho","Tao Poon","Bang Sue","Kampheang Phet","Chatuchak Park","Phahon Yothin","Lat Phrao",
                "Ratchadaphisek","Sutthisan","Huai Khwang","Thailand Cultural Centre","Phra Ram 9",
                "Phetchaburi","Sukhumvit","Queen Sirikit Centre","Klong Toei","Lumphini","Si Lom",
                "Sam Yan","Hua Lamphong","Wat Mangkon","Sam Yot","Sanam Chai","Itsaraphap","Tha Phra"
            ],
            "BTS_Sukhumvit": [
                "Kheha","Sai Luat","Phraek Sa","Srinagarindra","Pak Nam","Royal Thai Naval Academy","Chang Erawan","Pu Chao",
                "Samrong","Bearing","Bang Na","Udom Suk","Punnawithi","Bang Chak","On Nut","Phra Khanong","Ekkamai","Thong Lo",
                "Phrom Phong","Asok","Nana","Phloen Chit","Chit Lom","Siam","Ratchathewi","Phaya Thai","Victory Monument","Sanam Pao",
                "Ari","Saphan Khwai","Mo Chit","Ha Yaek Lat Phrao","Phahon Yothin 24","Ratchayothin","Sena Nikhom","Kasetsart University",
                "Royal Forest Department","Bang Bua","11th Infantry Regiment","Wat Phra Sri Mahathat","Phahon Yothin 59 ",
                "Sai Yud","Saphan Mai","Bhumiphol Adulyadej Hospital","Royal Thai Air Force Museum","Yaek Kor Por Aor","Khu Khot"
            ],
            "BTS_Silom": [
                "National Stadium","Siam","Ratchadamri","Sala Daeng","Chong Nonsi","Saint Louis","Surasak",
                "Saphan Taksin","Krung Thon Buri","Wongwian Yai","Pho Nimit","Talat Phlu","Wutthakat","Bang Wa"
            ],
            "MRT_Yellow": [
                "Lat Phrao","Phawana","Chok Chai 4","Lat Phrao 71","Lat Phrao 83","Mahat Thai","Lat Phrao 101","Bang Kapi",
                "Yaek Lam Sali","Si Kritha","Hua Mak","Kalan Tan","Si Nut","Srinagarindra 38","Suan Luang Rama IX","Si Udom",
                "Si Iam","Si La Salle","Si Bearing","Si Dan","Si Thepha","Thipphawan","Samrong"
            ],
            "Airport_Rail_Link": [
                "Phaya Thai","Ratchaprarop","Makkasan","Ramkhamhaeng","Hua Mak","Ban Thap Chang","Lad Krabang","Suvarnabhumi"
            ],
            "SRT_Red": [
                "Krung Thep(Bangkok Aphiwat)","Chatuchak","Wat Samien Nari","Bang Khen","Thung Song Hong","Lak Si","Kan Kheha",
                "Don Mueang","Lak Hok","Rangsit"
            ],
            "MRT_Pink": [
                "Nonthaburi Civic Center","Khae Rai","Sanambin Nam","Samakkhi","Royal Irrigation Department","Yaek Pak Kret",
                "Pak Kret Bypass","Chaeng Watthana-Pak Kret 28","Si Rat","Muang Thong Thani","Chaeng Watthana 14","Government Complex",
                "National Telecom","Lak Si","Rajabhat Phranakhon","Wat Phra Sri Mahathat","Ram Inthra 3","Lat Pla Khao",
                "Ram Inthra Kor Mor 4","Maiyalap","Vatcharaphol","Ram Inthra Kor Mor 6","Khu Bon","Ram Inthra Km 9","Outer RIng Rd-Ram Inthra",
                "Noppharat","Bang Chan","Setthabut Bamphen","Min Buri Market","Min Buri"
            ],
            "MRT_Purple": [
                "Tao Poon","Bang Son","Wong Sawang","Yaek Tiwanon","Ministry of Public Health","Nonthaburi Civic Center",
                "Bang Kraso","Yaek Nonthaburi 1","Phra Nang Klao Bridge","Sai Ma","Bang Rak Noi-Tha It","Bang Rak Yai","Bang Phlu",
                "Sam Yaek Bang Yai","Talad Bang Yai","Khlong Bang Phai"
            ],
        }

        # build graph (same structure)
        self.graph = defaultdict(lambda: defaultdict(set))
        for lname, slist in self.lines.items():
            for i in range(len(slist)-1):
                a = slist[i]; b = slist[i+1]
                self.graph[a][b].add(lname)
                self.graph[b][a].add(lname)


class FareCalculator(BaseCalculator):
    def __init__(self, user_multiplier=1.0):
        # call base to build lines & graph
        super().__init__()
        self.user_multiplier = user_multiplier

    def find_all_shortest_paths_bfs(self, start, end):
        try:
            if start == end:
                return [[start]]
            q = deque()
            q.append((start, [start]))
            visited_depth = {start: 0}
            shortest_paths = []
            min_hops = None
            while q:
                node, path = q.popleft()
                if min_hops is not None and len(path)-1 > min_hops:
                    continue
                for neigh in self.graph[node]:
                    if neigh in path:
                        continue
                    new_path = path + [neigh]
                    if neigh == end:
                        hops = len(new_path)-1
                        if min_hops is None:
                            min_hops = hops
                            shortest_paths = [new_path]
                        elif hops == min_hops:
                            shortest_paths.append(new_path)
                    else:
                        d = len(new_path)-1
                        if neigh not in visited_depth or d <= visited_depth[neigh]:
                            visited_depth[neigh] = d
                            q.append((neigh, new_path))
            return shortest_paths
        except Exception as e:
            print("find_all_shortest_paths_bfs error:", e)
            return []

    def choose_best_path(self, paths, mode):
        try:
            best = None
            best_metrics = None  
            for p in paths:
                segments = self._segments_for_path(p)
                hops = max(len(p)-1, 0)
                transfers = sum(1 for i in range(1, len(segments)) if segments[i][0] != segments[i-1][0]) if segments else 0
                total_time = BASE_TIME + PER_HOP_TIME * hops + TRANSFER_TIME * transfers
                per_station_time = total_time / max(len(p),1)
                fare = sum(self.fare_for_line(line, hops_segment) for line, hops_segment in segments)
                fare = round(fare * self.user_multiplier, 2)
                if best is None:
                    best = p
                    best_metrics = (hops, transfers, total_time, per_station_time, fare, segments)
                    continue
                if mode == "fastest":
                    if total_time < best_metrics[2]:
                        best, best_metrics = p, (hops, transfers, total_time, per_station_time, fare, segments)
                elif mode == "cheapest":
                    if fare < best_metrics[4]:
                        best, best_metrics = p, (hops, transfers, total_time, per_station_time, fare, segments)
                elif mode == "convenient":
                    if transfers < best_metrics[1] or (transfers == best_metrics[1] and hops < best_metrics[0]):
                        best, best_metrics = p, (hops, transfers, total_time, per_station_time, fare, segments)
                else:
                    if total_time < best_metrics[2]:
                        best, best_metrics = p, (hops, transfers, total_time, per_station_time, fare, segments)
            return best, best_metrics
        except Exception as e:
            print("choose_best_path error:", e)
            return None, None


    def _segments_for_path(self, path):
        try:
            if not path or len(path) < 2:
                return []
            edge_lines = []
            for i in range(len(path)-1):
                a = path[i]; b = path[i+1]
                lines = self.graph[a][b]
                chosen = None
                if edge_lines:
                    prev = edge_lines[-1]
                    if prev in lines:
                        chosen = prev
                if not chosen:
                    chosen = next(iter(lines))
                edge_lines.append(chosen)

            segments = []
            cur = edge_lines[0]; cnt = 1
            for ln in edge_lines[1:]:
                if ln == cur:
                    cnt += 1
                else:
                    segments.append((cur, cnt))
                    cur = ln; cnt = 1
            segments.append((cur, cnt))
            return segments
        except Exception as e:
            print("_segments_for_path error:", e)
            return []

    def fare_for_line(self, line_name, stations):
        try:
            if "MRT_Yellow" in line_name or line_name.startswith("MRT_Yellow"):
                if stations <= 4:
                    return 15
                elif 5 <= stations <= 8:
                    return 25
                elif 9 <= stations <= 12:
                    return 35
                else:
                    return 45

            if "MRT_Pink" in line_name or line_name.startswith("MRT_Pink"):
                pink_table = {1:15,2:21,3:25,4:29,5:32,6:36,7:39,8:42,9:45,10:45,11:44,12:45}
                if stations >= 13:
                    return 45
                return pink_table.get(stations, 45)

            if "SRT_Red" in line_name or "SRT" in line_name:
                base = 12; inc = 4
                fare = base + max(0, stations-1) * inc
                return min(fare, 42)

            if "Airport_Rail_Link" in line_name or "ARL" in line_name:
                table = {1:15,2:20,3:25,4:30,5:35,6:40,7:45}
                return table.get(stations if stations>=1 else 1, 45)

            if "BTS" in line_name or line_name.startswith("BTS_"):
                base = 17; inc = 2; cap = 59
                fare = base + max(0, stations-1) * inc
                return min(fare, cap)
            if "MRT" in line_name or line_name.startswith("MRT_"):
                base = 17; inc = 1; cap = 45
                fare = base + max(0, stations-1) * inc
                return min(fare, cap)

            base = 15; inc = 2
            return base + max(0, stations-1) * inc
        except Exception as e:
            print("fare_for_line error:", e)
            return 0

    def get_route_summary(self, path, segments):
        """Get comprehensive route summary with detailed information"""
        if not path or not segments:
            return {}
        
        total_stations = len(path)
        total_hops = total_stations - 1
        total_transfers = sum(1 for i in range(1, len(segments)) if segments[i][0] != segments[i-1][0]) if len(segments) > 1 else 0
        
        # Calculate times
        base_time = BASE_TIME
        travel_time = PER_HOP_TIME * total_hops
        transfer_time = TRANSFER_TIME * total_transfers
        total_time = base_time + travel_time + transfer_time
        
        # Calculate fares
        total_fare = sum(self.fare_for_line(line, hops) for line, hops in segments)
        discounted_fare = round(total_fare * self.user_multiplier, 2)
        
        return {
            'path': path,
            'segments': segments,
            'total_stations': total_stations,
            'total_hops': total_hops,
            'total_transfers': total_transfers,
            'base_time': base_time,
            'travel_time': travel_time,
            'transfer_time': transfer_time,
            'total_time': total_time,
            'total_fare': total_fare,
            'discounted_fare': discounted_fare,
            'user_multiplier': self.user_multiplier
        }

    def find_alternative_routes(self, start, end, max_routes=5):
        """Find multiple alternative routes between two stations"""
        try:
            all_paths = self.find_all_shortest_paths_bfs(start, end)
            if not all_paths:
                return []
            
            # Try to find paths with different characteristics
            alternative_routes = []
            modes = ['fastest', 'cheapest', 'convenient']
            
            for mode in modes:
                best_path, metrics = self.choose_best_path(all_paths, mode)
                if best_path and metrics:
                    route_info = {
                        'mode': mode,
                        'path': best_path,
                        'metrics': metrics,
                        'summary': self.get_route_summary(best_path, metrics[5])
                    }
                    # Avoid duplicates
                    if not any(r['path'] == best_path for r in alternative_routes):
                        alternative_routes.append(route_info)
            
            return alternative_routes[:max_routes]
        except Exception as e:
            print(f"find_alternative_routes error: {e}")
            return []

    def validate_stations(self, start, end):
        """Validate that both stations exist in the network"""
        start_exists = start in self.graph
        end_exists = end in self.graph
        return start_exists, end_exists, start_exists and end_exists

    def get_nearby_stations(self, station_name, max_distance=3):
        """Get stations within a certain number of hops from given station"""
        try:
            if station_name not in self.graph:
                return []
            
            visited = set()
            queue = deque([(station_name, 0)])
            nearby = []
            
            while queue:
                current, distance = queue.popleft()
                if current in visited or distance > max_distance:
                    continue
                    
                visited.add(current)
                if distance > 0:  # Don't include the station itself
                    nearby.append((current, distance))
                
                if distance < max_distance:
                    for neighbor in self.graph[current]:
                        if neighbor not in visited:
                            queue.append((neighbor, distance + 1))
            
            return sorted(nearby, key=lambda x: x[1])
        except Exception as e:
            print(f"get_nearby_stations error: {e}")
            return []

    def get_line_stations(self, line_name):
        """Get all stations for a specific line"""
        if line_name in self.lines:
            return self.lines[line_name].copy()
        return []

    def get_interchange_stations(self):
        """Find all interchange stations (stations served by multiple lines)"""
        try:
            station_lines = defaultdict(set)
            
            # Count lines for each station
            for line_name, stations in self.lines.items():
                for station in stations:
                    station_lines[station].add(line_name)
            
            # Return stations with multiple lines
            interchanges = {station: list(lines) for station, lines in station_lines.items() if len(lines) > 1}
            return interchanges
        except Exception as e:
            print(f"get_interchange_stations error: {e}")
            return {}


# small BaseApp to demonstrate inheritance (keeps MapApp code mostly unchanged)
class BaseApp:
    def run(self):
        try:
            self.window.mainloop()
        except Exception as e:
            print("BaseApp.run error:", e)


class MapApp(BaseApp):
    def __init__(self, user_multiplier=1.0, user_label="Adult"):
        self.user_multiplier = user_multiplier
        self.user_label = user_label

        self.window = tk.Tk()
        self.window.title("Bangkok Transportation Suggestion - Map")
        self.window.configure(bg="#f0f0f0")  # Light gray background
        
        self.window.geometry("1100x700")

        # Create menu bar
        self._create_menu_bar()

        top_frame = tk.Frame(self.window, bg="#f0f0f0")
        top_frame.pack(fill="x", padx=8, pady=6)

        self.info_label = tk.Label(top_frame, text=f"User: {self.user_label} (multiplier {self.user_multiplier})", 
                                 font=("Arial", 11), bg="#f0f0f0", fg="#000000")
        self.info_label.pack(side="left")

      
        self.mode_var = tk.StringVar(value="convenient")
        modes = [("Fastest", "fastest"), ("Cheapest", "cheapest"), ("Convenient", "convenient")]
        mode_frame = tk.Frame(top_frame, bg="#f0f0f0")
        mode_frame.pack(side="right")
        for text, val in modes:
            rb = tk.Radiobutton(mode_frame, text=text, variable=self.mode_var, value=val,
                              bg="#f0f0f0", fg="#000000", selectcolor="white", font=("Arial", 10))
            rb.pack(side="left", padx=6)

        
        self.canvas_frame = tk.Frame(self.window)
        self.canvas_frame.pack(fill="both", expand=True)

        self.canvas = tk.Canvas(self.canvas_frame, bg="white", scrollregion=(0,0,3000,2400), 
                               highlightthickness=0, relief=tk.FLAT)
        self.hbar = tk.Scrollbar(self.canvas_frame, orient="horizontal", command=self.canvas.xview)
        self.vbar = tk.Scrollbar(self.canvas_frame, orient="vertical", command=self.canvas.yview)
        self.canvas.configure(xscrollcommand=self.hbar.set, yscrollcommand=self.vbar.set)
        self.hbar.pack(side="bottom", fill="x")
        self.vbar.pack(side="right", fill="y")
        self.canvas.pack(side="left", fill="both", expand=True)

        self.start = None
        self.end = None
        self.stations_coords = {}  
        self.drawn_lines = set()


        # bind with safe wrapper to catch errors in click handler
        self.canvas.bind("<Button-1>", self._safe_on_canvas_click)

        # Keyboard shortcuts
        self._setup_keyboard_shortcuts()

        # register lines
        self._register_lines()

        bottom = tk.Label(self.window, text="Click a station to set START, then click another station to set END. Mode selects route criteria.", 
                         font=("Arial", 10), bg="#f0f0f0", fg="#000000")
        bottom.pack(fill="x", pady=6)

        # Status bar
        self.status_bar = tk.Label(self.window, text="Ready | Ctrl+F: Search | Ctrl+N: New Route | F1: Help", 
                                  relief=tk.SUNKEN, anchor="w", font=("Arial", 9), bg="#e0e0e0", fg="#000000")
        self.status_bar.pack(side="bottom", fill="x")

    def _create_menu_bar(self):
        """Create menu bar with various options"""
        try:
            menubar = tk.Menu(self.window)
            self.window.config(menu=menubar)

            # File menu
            file_menu = tk.Menu(menubar, tearoff=0)
            menubar.add_cascade(label="File", menu=file_menu)
            file_menu.add_command(label="New Route", command=self.clear_selection)
            file_menu.add_separator()
            file_menu.add_command(label="Exit", command=self.window.quit)

            # View menu
            view_menu = tk.Menu(menubar, tearoff=0)
            menubar.add_cascade(label="View", menu=view_menu)
            view_menu.add_command(label="Zoom to Fit", command=self.zoom_to_fit)
            view_menu.add_command(label="Clear Selection", command=self.clear_selection)

            # Tools menu
            tools_menu = tk.Menu(menubar, tearoff=0)
            menubar.add_cascade(label="Tools", menu=tools_menu)
            tools_menu.add_command(label="Search Station", command=self.search_station)
            tools_menu.add_command(label="Line Information", command=self.show_line_info)
            tools_menu.add_command(label="Find Interchanges", command=self.show_interchanges)

            # Help menu
            help_menu = tk.Menu(menubar, tearoff=0)
            menubar.add_cascade(label="Help", menu=help_menu)
            help_menu.add_command(label="About", command=self.show_about)
            help_menu.add_command(label="User Guide", command=self.show_user_guide)

        except Exception as e:
            print(f"_create_menu_bar error: {e}")

    def show_interchanges(self):
        """Show all interchange stations"""
        try:
            calc = FareCalculator()
            interchanges = calc.get_interchange_stations()
            
            interchange_dlg = tk.Toplevel(self.window)
            interchange_dlg.title("Interchange Stations")
            interchange_dlg.geometry("450x400")
            interchange_dlg.transient(self.window)
            
            tk.Label(interchange_dlg, text="Interchange Stations", font=("Arial", 14, "bold")).pack(pady=10)
            
            # Create frame with scrollbar
            list_frame = tk.Frame(interchange_dlg)
            list_frame.pack(fill="both", expand=True, padx=20, pady=10)
            
            # Treeview for better display
            cols = ("Station", "Lines")
            tree = ttk.Treeview(list_frame, columns=cols, show="headings", height=15)
            tree.heading("Station", text="Station Name")
            tree.heading("Lines", text="Connected Lines")
            tree.column("Station", width=200)
            tree.column("Lines", width=220)
            
            scrollbar = ttk.Scrollbar(list_frame, orient="vertical", command=tree.yview)
            tree.configure(yscrollcommand=scrollbar.set)
            
            for station, lines in sorted(interchanges.items()):
                line_names = [get_line_display_name(line) for line in lines]
                tree.insert("", "end", values=(station, " | ".join(line_names)))
            
            tree.pack(side="left", fill="both", expand=True)
            scrollbar.pack(side="right", fill="y")
            
            tk.Button(interchange_dlg, text="Close", command=interchange_dlg.destroy).pack(pady=10)
            
        except Exception as e:
            print(f"show_interchanges error: {e}")

    def show_about(self):
        """Show about dialog"""
        try:
            about_dlg = tk.Toplevel(self.window)
            about_dlg.title("About")
            about_dlg.geometry("400x300")
            about_dlg.transient(self.window)
            about_dlg.grab_set()
            
            tk.Label(about_dlg, text="Bangkok Transportation Suggestion", 
                    font=("Arial", 16, "bold")).pack(pady=(20, 10))
            tk.Label(about_dlg, text="Version 2.0", font=("Arial", 12)).pack()
            tk.Label(about_dlg, text="Advanced Route Planning System", 
                    font=("Arial", 11)).pack(pady=(5, 20))
            
            info_text = """Features:
• Route optimization by time, cost, or convenience
• Multi-line route planning with transfers
• Real-time fare calculation with user discounts
• Interactive map with all Bangkok transit lines
• Station search and information system
• Export functionality for route details

Supported Lines:
• MRT Blue Line & Extension
• BTS Sukhumvit & Silom Lines  
• MRT Yellow, Pink, Purple Lines
• Airport Rail Link
• SRT Red Line"""
            
            text_widget = tk.Text(about_dlg, wrap="word", height=12, width=45)
            text_widget.insert("1.0", info_text)
            text_widget.config(state="disabled")
            text_widget.pack(padx=20, pady=10)
            
            tk.Button(about_dlg, text="Close", command=about_dlg.destroy).pack(pady=10)
            
        except Exception as e:
            print(f"show_about error: {e}")

    def show_user_guide(self):
        """Show user guide dialog"""
        try:
            guide_dlg = tk.Toplevel(self.window)
            guide_dlg.title("User Guide")
            guide_dlg.geometry("500x400")
            guide_dlg.transient(self.window)
            
            tk.Label(guide_dlg, text="How to Use", font=("Arial", 16, "bold")).pack(pady=(20, 10))
            
            guide_text = """1. Setting Up Your Route:
   • Click on any station to set as your starting point
   • Click on another station to set as your destination
   • The system will automatically calculate the optimal route

2. Route Optimization Modes:
   • Fastest: Minimizes total travel time
   • Cheapest: Minimizes total fare cost  
   • Convenient: Minimizes transfers between lines

3. User Types:
   • Student: 10% discount on all fares
   • Adult: Standard pricing
   • Elder: 50% discount on all fares

4. Reading Results:
   • Total time includes base time, travel time, and transfer time
   • Fare breakdown shows cost per line segment
   • Path shows all stations in your route

5. Additional Features:
   • Search stations using Tools > Search Station
   • View line information and interchange stations
   • Export route details to text file
   • Clear selection to start over

6. Navigation:
   • Use mouse wheel or scrollbars to navigate the map
   • Zoom to Fit centers and scales the entire network"""
            
            text_widget = tk.Text(guide_dlg, wrap="word", width=60, height=20)
            scrollbar_guide = ttk.Scrollbar(guide_dlg, orient="vertical", command=text_widget.yview)
            text_widget.configure(yscrollcommand=scrollbar_guide.set)
            
            text_widget.insert("1.0", guide_text)
            text_widget.config(state="disabled")
            
            text_widget.pack(side="left", fill="both", expand=True, padx=(20, 0), pady=10)
            scrollbar_guide.pack(side="right", fill="y", padx=(0, 20), pady=10)
            
            tk.Button(guide_dlg, text="Close", command=guide_dlg.destroy).pack(pady=10)
            
        except Exception as e:
            print(f"show_user_guide error: {e}")

    def _show_message(self, text):
        """Update info label and status bar with message"""
        try:
            self.info_label.config(text=f"User: {self.user_label} | {text}", fg="#000000")
            if hasattr(self, 'status_bar'):
                self.status_bar.config(text=text, fg="#000000")
        except Exception as e:
            print("_show_message error:", e)

    def _flash_station(self, name, color):
        """Flash a station with the given color to highlight it"""
        try:
            if name in self.stations_coords:
                x, y = self.stations_coords[name]
                oval = self.canvas.create_oval(x-12, y-12, x+12, y+12, outline=color, width=3, tags=("tmp_high",))
                self.window.after(700, lambda: self.canvas.delete(oval))
        except Exception as e:
            print("_flash_station error:", e)

    def on_canvas_click(self, event):
        """Handle canvas click events for station selection"""
        try:
            x = self.canvas.canvasx(event.x)
            y = self.canvas.canvasy(event.y)
            clicked = self.canvas.find_overlapping(x, y, x, y)
            
            for item in clicked:
                tags = self.canvas.gettags(item)
                for tag in tags:
                    if tag in self.stations_coords:
                        if self.start is None:
                            self.start = tag
                            self._flash_station(tag, "green")
                            self._show_message(f"Start set: {tag}")
                        else:
                            self.end = tag
                            self._flash_station(tag, "red")
                            self._show_message(f"End set: {tag} | Computing route...")
                            self._compute_and_show()
                            # Reset selection
                            self.start = None
                            self.end = None
                        return
        except Exception as e:
            print("on_canvas_click error:", e)
            try:
                self._show_message("Error processing click")
            except Exception:
                pass

    def _compute_and_show(self):
        """Compute the optimal route and show results"""
        try:
            calc = FareCalculator(user_multiplier=self.user_multiplier)
            
            # Find all possible paths
            paths = calc.find_all_shortest_paths_bfs(self.start, self.end)
            if not paths:
                self._show_message(f"No path found: {self.start} → {self.end}")
                return
            
            # Choose best path based on selected mode
            mode = self.mode_var.get()
            best_path, metrics = calc.choose_best_path(paths, mode)
            if best_path is None:
                self._show_message("No suitable path found")
                return
            
            # Extract metrics
            hops, transfers, total_time, per_station_time, fare, segments = metrics
            
            # Show detailed results
            DetailWindow(self.window, start=self.start, end=self.end, mode=mode, path=best_path,
                        hops=hops, transfers=transfers, total_time=total_time,
                        avg_time=per_station_time, fare=fare, segments=segments, multiplier=self.user_multiplier)
        except Exception as e:
            print("_compute_and_show error:", e)
            try:
                self._show_message("Error computing route")
            except Exception:
                pass

    def _safe_on_canvas_click(self, event):
        """Safe wrapper for canvas click events"""
        try:
            self.on_canvas_click(event)
        except Exception as e:
            print("on_canvas_click wrapper caught:", e)
            try:
                self._show_message("Error processing click.")
            except Exception:
                pass

    def _setup_keyboard_shortcuts(self):
        """Set up keyboard shortcuts for common actions"""
        try:
            # Bind keyboard shortcuts
            self.window.bind('<Control-n>', lambda e: self.clear_selection())
            self.window.bind('<Control-f>', lambda e: self.search_station())
            self.window.bind('<Control-i>', lambda e: self.show_line_info())
            self.window.bind('<Control-h>', lambda e: self.show_user_guide())
            self.window.bind('<Escape>', lambda e: self.clear_selection())
            self.window.bind('<F1>', lambda e: self.show_user_guide())
            
            # Focus the window so it can receive keyboard events
            self.window.focus_set()
        except Exception as e:
            print(f"_setup_keyboard_shortcuts error: {e}")

    def clear_selection(self):
        """Clear current start and end selection"""
        self.start = None
        self.end = None
        self._show_message("Selection cleared")
        # Remove any temporary highlights
        self.canvas.delete("tmp_high")

    def zoom_to_fit(self):
        """Zoom canvas to fit all content"""
        try:
            self.canvas.config(scrollregion=self.canvas.bbox("all"))
            # Center the view
            bbox = self.canvas.bbox("all")
            if bbox:
                width = bbox[2] - bbox[0]
                height = bbox[3] - bbox[1]
                canvas_width = self.canvas.winfo_width()
                canvas_height = self.canvas.winfo_height()
                
                x_center = (bbox[0] + bbox[2]) / 2
                y_center = (bbox[1] + bbox[3]) / 2
                
                # Calculate scale to fit
                scale_x = canvas_width / width if width > 0 else 1
                scale_y = canvas_height / height if height > 0 else 1
                scale = min(scale_x, scale_y, 1)  # Don't zoom in beyond 100%
                
                # Set scroll region
                self.canvas.xview_moveto((x_center - canvas_width/2) / width)
                self.canvas.yview_moveto((y_center - canvas_height/2) / height)
        except Exception as e:
            print(f"zoom_to_fit error: {e}")

    def search_station(self):
        """Open station search dialog"""
        try:
            search_dlg = tk.Toplevel(self.window)
            search_dlg.title("Search Station")
            search_dlg.geometry("300x400")
            search_dlg.transient(self.window)
            search_dlg.grab_set()
            
            tk.Label(search_dlg, text="Search for a station:", font=("Arial", 11)).pack(pady=10)
            
            search_var = tk.StringVar()
            search_entry = tk.Entry(search_dlg, textvariable=search_var, font=("Arial", 10))
            search_entry.pack(pady=5, padx=20, fill="x")
            
            # Station listbox
            listframe = tk.Frame(search_dlg)
            listframe.pack(fill="both", expand=True, padx=20, pady=10)
            
            listbox = tk.Listbox(listframe, font=("Arial", 9))
            scrollbar = tk.Scrollbar(listframe, orient="vertical", command=listbox.yview)
            listbox.configure(yscrollcommand=scrollbar.set)
            
            listbox.pack(side="left", fill="both", expand=True)
            scrollbar.pack(side="right", fill="y")
            
            # Get all stations
            calc = FareCalculator()
            all_stations = set()
            for stations in calc.lines.values():
                all_stations.update(stations)
            all_stations = sorted(all_stations)
            
            def update_list(*args):
                search_text = search_var.get().lower()
                listbox.delete(0, tk.END)
                for station in all_stations:
                    if search_text in station.lower():
                        listbox.insert(tk.END, station)
            
            def on_station_select():
                selection = listbox.curselection()
                if selection:
                    station = listbox.get(selection[0])
                    search_dlg.destroy()
                    self.show_station_info(station)
            
            search_var.trace('w', update_list)
            listbox.bind('<Double-Button-1>', lambda e: on_station_select())
            
            # Initial population
            update_list()
            
            # Buttons
            btn_frame = tk.Frame(search_dlg)
            btn_frame.pack(pady=10)
            tk.Button(btn_frame, text="Select", command=on_station_select).pack(side="left", padx=5)
            tk.Button(btn_frame, text="Cancel", command=search_dlg.destroy).pack(side="left", padx=5)
            
            search_entry.focus()
            
        except Exception as e:
            print(f"search_station error: {e}")

    def show_station_info(self, station_name):
        """Show detailed information about a station"""
        try:
            calc = FareCalculator(self.user_multiplier)
            
            # Get interchange information
            interchanges = calc.get_interchange_stations()
            lines = interchanges.get(station_name, [])
            
            # Get nearby stations
            nearby = calc.get_nearby_stations(station_name, 2)
            
            # Create info dialog
            info_dlg = tk.Toplevel(self.window)
            info_dlg.title(f"Station Info: {station_name}")
            info_dlg.geometry("400x300")
            info_dlg.transient(self.window)
            
            # Station name header
            header = tk.Label(info_dlg, text=station_name, font=("Arial", 14, "bold"))
            header.pack(pady=10)
            
            # Lines information
            if lines:
                tk.Label(info_dlg, text="Lines:", font=("Arial", 11, "bold")).pack(anchor="w", padx=10)
                for line in lines:
                    line_display = get_line_display_name(line)
                    color = LINE_COLORS.get(line, "#000000")
                    tk.Label(info_dlg, text=f"• {line_display}", fg=color, font=("Arial", 10)).pack(anchor="w", padx=20)
            
            # Nearby stations
            if nearby:
                tk.Label(info_dlg, text="\nNearby Stations:", font=("Arial", 11, "bold")).pack(anchor="w", padx=10)
                for station, distance in nearby[:5]:  # Show top 5
                    tk.Label(info_dlg, text=f"• {station} ({distance} hops away)", font=("Arial", 9)).pack(anchor="w", padx=20)
            
            # Close button
            tk.Button(info_dlg, text="Close", command=info_dlg.destroy).pack(pady=20)
            
        except Exception as e:
            print(f"show_station_info error: {e}")

    def show_line_info(self):
        """Show information about all lines"""
        try:
            lines_dlg = tk.Toplevel(self.window)
            lines_dlg.title("Line Information")
            lines_dlg.geometry("500x400")
            lines_dlg.transient(self.window)
            
            # Create notebook for tabs
            notebook = ttk.Notebook(lines_dlg)
            notebook.pack(fill="both", expand=True, padx=10, pady=10)
            
            calc = FareCalculator()
            
            for line_code, stations in calc.lines.items():
                frame = ttk.Frame(notebook)
                notebook.add(frame, text=get_line_display_name(line_code))
                
                # Line info
                info_frame = tk.Frame(frame)
                info_frame.pack(fill="x", padx=10, pady=5)
                
                tk.Label(info_frame, text=f"Stations: {len(stations)}", font=("Arial", 10)).pack(anchor="w")
                tk.Label(info_frame, text=f"Color: {LINE_COLORS.get(line_code, 'Unknown')}", 
                        fg=LINE_COLORS.get(line_code, "#000000"), font=("Arial", 10)).pack(anchor="w")
                
                # Station list
                list_frame = tk.Frame(frame)
                list_frame.pack(fill="both", expand=True, padx=10, pady=5)
                
                listbox = tk.Listbox(list_frame, font=("Arial", 9))
                scrollbar2 = tk.Scrollbar(list_frame, orient="vertical", command=listbox.yview)
                listbox.configure(yscrollcommand=scrollbar2.set)
                
                for station in stations:
                    listbox.insert(tk.END, station)
                
                listbox.pack(side="left", fill="both", expand=True)
                scrollbar2.pack(side="right", fill="y")
            
            tk.Button(lines_dlg, text="Close", command=lines_dlg.destroy).pack(pady=10)
            
        except Exception as e:
            print(f"show_line_info error: {e}")

    def _register_lines(self):
        """Register all transit lines and draw them on the map"""
        try:
            # (same registration code as original - unchanged except wrapped for safety where necessary)
            blue_stations = {
                "Lak Song": (500, 200),
                "Bang Khae": (600, 200),
                "Phasi Charoen": (700, 200),
                "Phetkasem 48": (800, 200),
                "Bang Wa": (900, 200),
                "Bang Phai": (1000, 200),

                "Tha Phra": (1100, 200),
                "Charan 13": (1100, 300),
                "Fai Chai": (1100, 400),
                "Bang Khun Non": (1100, 500),
                "Bang Yi Khan": (1100, 600),
                "Sirindhorn": (1100, 700),
                "Bang Phlat": (1100, 800),
                "Bang O": (1100, 900),
                "Bang Pho": (1200, 900),
                "Tao Poon": (1300, 900),
                "Bang Sue": (1400, 900),
                "Kampheang Phet": (1500, 900),
                "Chatuchak Park": (1600, 900),
                "Phahon Yothin": (1600, 1000),
                "Lat Phrao": (1700, 1000),
                "Ratchadaphisek": (1800, 1000),
                "Sutthisan": (1900, 1000),
                "Huai Khwang": (1900, 900),
                "Thailand Cultural Centre": (1900, 800),
                "Phra Ram 9": (1900, 700),
                "Phetchaburi": (1900, 600),
                "Sukhumvit": (1900, 500),
                "Queen Sirikit Centre": (1900,400),
                "Klong Toei": (1900, 300),
                "Lumphini": (1900, 200),
                "Si Lom": (1800, 200),
                "Sam Yan": (1700, 200),
                "Hua Lamphong": (1600, 200),
                "Wat Mangkon": (1500, 200),
                "Sam Yot": (1400, 200),
                "Sanam Chai": (1300, 200),
                "Itsaraphap": (1200, 200),
            }
        
            blue_ring = [
                "Tha Phra","Charan 13","Fai Chai","Bang Khun Non","Bang Yi Khan","Sirindhorn","Bang Phlat","Bang O",
                "Bang Pho","Tao Poon","Bang Sue","Kampheang Phet","Chatuchak Park","Phahon Yothin","Lat Phrao",
                "Ratchadaphisek","Sutthisan","Huai Khwang","Thailand Cultural Centre","Phra Ram 9",
                "Phetchaburi","Sukhumvit","Queen Sirikit Centre","Klong Toei","Lumphini","Si Lom",
                "Sam Yan","Hua Lamphong","Wat Mangkon","Sam Yot","Sanam Chai","Itsaraphap","Tha Phra"
            ]
        
            branch = ["Tha Phra", "Bang Wa", "Phetkasem 48", "Phasi Charoen", "Bang Khae", "Lak Song"]

            # Draw blue ring
            for i in range(len(blue_ring)-1):
                a = blue_ring[i]; b = blue_ring[i+1]
                if a in blue_stations and b in blue_stations:
                    x1,y1 = blue_stations[a]; x2,y2 = blue_stations[b]
                    self._draw_line(x1, -y1, x2, -y2, LINE_COLORS.get("MRT_Blue","#1E5AA8"))
        
            # Draw branch
            for i in range(len(branch)-1):
                a=branch[i]; b=branch[i+1]
                if a in blue_stations and b in blue_stations:
                    x1,y1=blue_stations[a]; x2,y2=blue_stations[b]
                    self._draw_line(x1, -y1, x2, -y2, LINE_COLORS.get("MRT_Blue_Branch","#1C64F2"))

            # Place blue stations
            for name,(x,y) in blue_stations.items():
                self._place_station(name, x, -y, LINE_COLORS.get("MRT_Blue","#1E5AA8"), 
                                   interchange=(name in ["Tao Poon","Lat Phrao","Hua Lamphong","Siam","Bang Wa"]))

            # BTS Sukhumvit stations
            bts_suk = {
                "Kheha":(2100,-1200),"Sai Luat":(2100,-1100),"Phraek Sa":(2100,-1000),"Srinagarindra":(2100,-900),
                "Pak Nam":(2100,-800),"Royal Thai Naval Academy":(2100,-700),"Chang Erawan":(2100,-600),"Pu Chao":(2100,-500),
                "Samrong":(2100,-400),"Bearing":(2100,-300),"Bang Na":(2100,-200),"Udom Suk":(2100,-100),
                "Punnawithi":(2100,0),"Bang Chak":(2100,100),"On Nut":(2100,200),"Phra Khanong":(2100,300),
                "Ekkamai":(2100,400),"Thong Lo":(2100,500),"Phrom Phong":(2000,500),"Asok":(1900,500),
                "Nana":(1825,500),"Phloen Chit":(1750,500),"Chit Lom":(1675,500),"Siam":(1600,500),
                "Ratchathewi":(1600,550),"Phaya Thai":(1600,600),"Victory Monument":(1600,650),"Sanam Pao":(1600,700),
                "Ari":(1600,750),"Saphan Khwai":(1600,800),"Mo Chit":(1600,900),"Ha Yaek Lat Phrao":(1600,1000),
                "Phahon Yothin 24":(1600,1100),"Ratchayothin":(1600,1200),"Sena Nikhom":(1600,1300),"Kasetsart University":(1600,1400),
                "Royal Forest Department":(1600,1500),"Bang Bua":(1600,1600),"11th Infantry Regiment":(1600,1700),"Wat Phra Sri Mahathat":(1600,1800),
                "Phahon Yothin 59 ":(1600,1900),"Sai Yud":(1600,2000),"Saphan Mai":(1600,2100),"Bhumiphol Adulyadej Hospital":(1600,2200),
                "Royal Thai Air Force Museum":(1600,2300),"Yaek Kor Por Aor":(1600,2400),"Khu Khot":(1600,2500)
            }
            bts_seq = ["Kheha","Sai Luat","Phraek Sa","Srinagarindra","Pak Nam","Royal Thai Naval Academy","Chang Erawan","Pu Chao",
                       "Samrong","Bearing","Bang Na","Udom Suk","Punnawithi","Bang Chak","On Nut","Phra Khanong","Ekkamai","Thong Lo",
                       "Phrom Phong","Asok","Nana","Phloen Chit","Chit Lom","Siam","Ratchathewi","Phaya Thai","Victory Monument","Sanam Pao",
                       "Ari","Saphan Khwai","Mo Chit","Ha Yaek Lat Phrao","Phahon Yothin 24","Ratchayothin","Sena Nikhom","Kasetsart University",
                       "Royal Forest Department","Bang Bua","11th Infantry Regiment","Wat Phra Sri Mahathat","Phahon Yothin 59 ","Sai Yud",
                       "Saphan Mai","Bhumiphol Adulyadej Hospital","Royal Thai Air Force Museum","Yaek Kor Por Aor","Khu Khot"]
                       
            for i in range(len(bts_seq)-1):
                a=bts_seq[i]; b=bts_seq[i+1]
                if a in bts_suk and b in bts_suk:
                    x1,y1=bts_suk[a]; x2,y2=bts_suk[b]
                    self._draw_line(x1, -y1, x2, -y2, LINE_COLORS.get("BTS_Sukhumvit","#9CCB3B"))
                    
            for name,(x,y) in bts_suk.items():
                self._place_station(name, x, -y, LINE_COLORS.get("BTS_Sukhumvit","#9CCB3B"),
                                    interchange=(name in {"Mo Chit","Ha Yaek Lat Phrao","Phaya Thai","Siam","Asok","Wat Phra Sri Mahathat","Samrong"}))

            # Set canvas scroll region
            self.canvas.config(scrollregion=self.canvas.bbox("all"))
            
        except Exception as e:
            print(f"_register_lines error: {e}")

    def _draw_line(self, x1, y1, x2, y2, color):
        """Draw a line on the canvas"""
        try:
            key = tuple(sorted([(round(x1),round(y1)),(round(x2),round(y2))]))
            if key in self.drawn_lines:
                self.canvas.create_line(x1,y1,x2,y2, fill=color, width=6, dash=(8,6))
            else:
                self.canvas.create_line(x1,y1,x2,y2, fill=color, width=6)
                self.drawn_lines.add(key)
        except Exception as e:
            print(f"_draw_line error: {e}")

    def _place_station(self, name, x, y, color, interchange=False):
        """Place a station on the canvas"""
        try:
            r = 9
            fill = "white" if interchange else color
            # Create station circle
            self.canvas.create_oval(x-r, y-r, x+r, y+r, fill=fill, outline="#222", width=2, tags=(name,))
            # Create station text with high contrast - positioned to avoid overlap with lines
            text_color = "#000000"  # Always use black text for better visibility
            self.canvas.create_text(x+35, y+25, text=name, anchor="w", font=("Arial", 8, "bold"), 
                                  fill=text_color, tags=(name,))
            self.stations_coords[name] = (x,y)
        except Exception as e:
            print(f"_place_station error: {e}")

    def run(self):
        # inherited BaseApp.run could be used, but keep this explicit to preserve behavior
        try:
            self.window.mainloop()
        except Exception as e:
            print("mainloop error:", e)


class DetailWindow:
    def __init__(self, parent, start, end, mode, path, hops, transfers, total_time, avg_time, fare, segments, multiplier):
        try:
            dlg = tk.Toplevel(parent)
            dlg.title("Route Details")
            dlg.geometry("700x420")
            dlg.transient(parent)
            dlg.grab_set()

            header = tk.Label(dlg, text=f"{start} → {end}  (Mode: {mode.capitalize()})", font=("Arial", 12, "bold"))
            header.pack(pady=(12,6))

            # Summary frame
            sumf = tk.Frame(dlg)
            sumf.pack(fill="x", padx=12)
            tk.Label(sumf, text=f"Stations (count): {len(path)}    Hops: {hops}    Transfers: {transfers}", anchor="w").pack(fill="x")
            tk.Label(sumf, text=f"Estimated total time: {total_time:.1f} min    Avg per station: {avg_time:.2f} min", anchor="w").pack(fill="x")
            tk.Label(sumf, text=f"Total fare (after multiplier {multiplier}): {fare:.2f} THB", fg="darkgreen", anchor="w").pack(fill="x", pady=(4,6))

            # Path frame
            path_frame = tk.Frame(dlg)
            path_frame.pack(fill="both", expand=True, padx=12, pady=(4,8))
            tk.Label(path_frame, text="Full path (stations):", font=("Arial", 10, "underline")).pack(anchor="w")
            txt_path = tk.Text(path_frame, height=3, wrap="word")
            txt_path.insert("1.0", " → ".join(path))
            txt_path.config(state="disabled")
            txt_path.pack(fill="x", pady=(2,6))

            # Segments frame
            seg_frame = tk.Frame(dlg)
            seg_frame.pack(fill="both", expand=True, padx=12)
            tk.Label(seg_frame, text="Segments and fare breakdown:", font=("Arial", 10, "underline")).pack(anchor="w")
            cols = ("Line", "Hops", "Fare (THB)", "Color")
            tree = ttk.Treeview(seg_frame, columns=cols, show="headings", height=6)
            for c in cols:
                tree.heading(c, text=c)
            tree.column("Line", width=260)
            tree.column("Hops", width=80, anchor="center")
            tree.column("Fare (THB)", width=100, anchor="e")
            tree.column("Color", width=80, anchor="center")
            tree.pack(fill="both", expand=True, pady=(6,4))

            # Add segments to tree
            for line, hops_segment in segments:
                # Calculate fare for this segment
                raw_fare = FareCalculator(user_multiplier=1.0).fare_for_line(line, hops_segment)
                # Apply user multiplier
                fare_segment = round(raw_fare * multiplier, 2)
                color = LINE_COLORS.get(line, "#AAAAAA")
                tree.insert("", "end", values=(get_line_display_name(line), hops_segment, f"{fare_segment:.2f}", color))

            # Close button
            btn = tk.Button(dlg, text="Close", command=dlg.destroy)
            btn.pack(pady=8)
        except Exception as e:
            print("DetailWindow build error:", e)
            try:
                fallback = tk.Toplevel(parent)
                fallback.title("Route Details - Error")
                tk.Label(fallback, text="Could not build details window.").pack(padx=12, pady=12)
                tk.Button(fallback, text="Close", command=fallback.destroy).pack(pady=8)
            except Exception as e2:
                print("DetailWindow fallback error:", e2)
if __name__ == "__main__":
    mult, label = ask_user_type()
    app = MapApp(user_multiplier=mult, user_label=label)
    app.run()