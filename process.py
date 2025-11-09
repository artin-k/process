import matplotlib
matplotlib.use('TkAgg')
import matplotlib.pyplot as plt


# -------------------------------
# تعریف کلاس پردازه
# -------------------------------
class Process:
    def __init__(self, pid, arrival, burst, priority):
        self.pid = pid
        self.arrival = arrival
        self.burst = burst
        self.priority = priority
        self.remaining = burst
        self.completion = 0
        self.waiting = 0
        self.turnaround = 0


def print_results(title, plist):
    print(f"\n=== {title} ===")
    print("PID\tAT\tBT\tCT\tTAT\tWT")
    for p in plist:
        print(f"{p.pid}\t{p.arrival}\t{p.burst}\t{p.completion}\t{p.turnaround}\t{p.waiting}")
    avg_w = sum(p.waiting for p in plist) / len(plist)
    avg_t = sum(p.turnaround for p in plist) / len(plist)
    print(f"Average WT: {avg_w:.2f}, Average TAT: {avg_t:.2f}")
    return avg_w, avg_t


# -------------------------------
# 1️ FCFS
# -------------------------------
def fcfs(processes):
    plist = sorted([Process(p.pid, p.arrival, p.burst, p.priority) for p in processes], key=lambda x: x.arrival)
    time = 0
    schedule = []
    for p in plist:
        start = max(time, p.arrival)
        end = start + p.burst
        schedule.append((p.pid, start, end))
        p.completion = end
        p.turnaround = end - p.arrival
        p.waiting = p.turnaround - p.burst
        time = end
    print_results("FCFS", plist)
    return schedule


# -------------------------------
# 2️ SJF (Non-preemptive)
# -------------------------------
def sjf(processes):
    plist = [Process(p.pid, p.arrival, p.burst, p.priority) for p in processes]
    completed = []
    schedule = []
    time = 0
    while plist:
        ready = [p for p in plist if p.arrival <= time]
        if not ready:
            time = min(p.arrival for p in plist)
            continue
        current = min(ready, key=lambda x: x.burst)
        start = time
        end = start + current.burst
        schedule.append((current.pid, start, end))
        time = end
        current.completion = end
        current.turnaround = end - current.arrival
        current.waiting = current.turnaround - current.burst
        completed.append(current)
        plist.remove(current)
    print_results("SJF", completed)
    return schedule


# -------------------------------
# 3️ Priority Scheduling
# -------------------------------
def priority_sched(processes):
    plist = [Process(p.pid, p.arrival, p.burst, p.priority) for p in processes]
    completed = []
    schedule = []
    time = 0
    while plist:
        ready = [p for p in plist if p.arrival <= time]
        if not ready:
            time = min(p.arrival for p in plist)
            continue
        current = min(ready, key=lambda x: x.priority)
        start = time
        end = start + current.burst
        schedule.append((current.pid, start, end))
        time = end
        current.completion = end
        current.turnaround = end - current.arrival
        current.waiting = current.turnaround - current.burst
        completed.append(current)
        plist.remove(current)
    print_results("Priority", completed)
    return schedule


# -------------------------------
# 4 Round Robin (q = 2)
# -------------------------------
def round_robin(processes, quantum):
    plist = [Process(p.pid, p.arrival, p.burst, p.priority) for p in processes]
    plist.sort(key=lambda x: x.arrival)
    time = 0
    queue = []
    completed = []
    schedule = []
    while plist or queue:
        while plist and plist[0].arrival <= time:
            queue.append(plist.pop(0))
        if not queue:
            time = plist[0].arrival
            continue
        current = queue.pop(0)
        exec_time = min(quantum, current.remaining)
        start = time
        time += exec_time
        current.remaining -= exec_time
        schedule.append((current.pid, start, time))
        while plist and plist[0].arrival <= time:
            queue.append(plist.pop(0))
        if current.remaining == 0:
            current.completion = time
            current.turnaround = current.completion - current.arrival
            current.waiting = current.turnaround - current.burst
            completed.append(current)
        else:
            queue.append(current)
    print_results(f"Round Robin (q={quantum})", completed)
    return schedule


# -------------------------------
# تابع رسم نمودار گانت
# -------------------------------
def plot_all_gantts(schedules):
    """
    schedules: list of tuples [(title, schedule_list), ...]
    schedule_list = [("P1", start, end), ...]
    """
    n = len(schedules)
    fig, axes = plt.subplots(nrows=n, ncols=1, figsize=(10, 2.2*n), sharex=True)

    if n == 1:
        axes = [axes]

    for ax, (title, schedule) in zip(axes, schedules):
        for (pid, s, e) in schedule:
            ax.barh(0, e - s, left=s, height=0.6, edgecolor="black")
            ax.text((s + e)/2, 0, pid, va="center", ha="center", fontsize=9)
        boundaries = sorted(set([t for _, s, e in schedule for t in (s, e)]))
        ax.set_xticks(boundaries)
        ax.set_yticks([])
        ax.set_title(title)
        ax.grid(axis="x", linestyle=":", alpha=0.6)

    axes[-1].set_xlabel("Time")
    plt.tight_layout()
    plt.show()


# -------------------------------
# 🔹 اجرای برنامه
# -------------------------------
processes = [
    Process("P1", 0, 5, 2),
    Process("P2", 1, 3, 1),
    Process("P3", 2, 8, 4),
    Process("P4", 3, 6, 3)
]

fcfs_schedule = fcfs(processes)
sjf_schedule = sjf(processes)
priority_schedule = priority_sched(processes)
rr_schedule = round_robin(processes, quantum=2)

plot_all_gantts([
    ("FCFS", fcfs_schedule),
    ("SJF", sjf_schedule),
    ("Priority Scheduling", priority_schedule),
    ("Round Robin (q=2)", rr_schedule)
])

