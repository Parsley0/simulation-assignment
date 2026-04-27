import random
import math

# -----------------------------
# Constants
# -----------------------------
Q_LIMIT = 100
BUSY = 1
IDLE = 0

# -----------------------------
# Global Variables
# -----------------------------
server_status = IDLE
num_in_q = 0
sim_time = 0.0
time_last_event = 0.0

num_custs_delayed = 0
total_of_delays = 0.0
area_num_in_q = 0.0
area_server_status = 0.0

time_next_event = [0.0, 0.0, 0.0]
time_arrival = []

mean_interarrival = 0.0
mean_service = 0.0
num_delays_required = 0

next_event_type = 0

infile = None
outfile = None


# -----------------------------
# Exponential Distribution
# -----------------------------
def expon(mean):
    return -mean * math.log(random.random())


# -----------------------------
# Initialize
# -----------------------------
def initialize():
    global sim_time, server_status, num_in_q, time_last_event
    global num_custs_delayed, total_of_delays
    global area_num_in_q, area_server_status
    global time_next_event, time_arrival

    sim_time = 0.0
    server_status = IDLE
    num_in_q = 0
    time_last_event = 0.0

    num_custs_delayed = 0
    total_of_delays = 0.0
    area_num_in_q = 0.0
    area_server_status = 0.0

    time_arrival = []

    time_next_event[1] = sim_time + expon(mean_interarrival)
    time_next_event[2] = float('inf')


# -----------------------------
# Timing
# -----------------------------
def timing():
    global sim_time, next_event_type

    min_time = float('inf')
    next_event_type = 0

    for i in [1, 2]:
        if time_next_event[i] < min_time:
            min_time = time_next_event[i]
            next_event_type = i

    if next_event_type == 0:
        outfile.write(f"\nEvent list empty at time {sim_time}")
        exit(1)

    sim_time = min_time


# -----------------------------
# Update Stats
# -----------------------------
def update_time_avg_stats():
    global time_last_event, area_num_in_q, area_server_status

    time_since_last_event = sim_time - time_last_event
    time_last_event = sim_time

    area_num_in_q += num_in_q * time_since_last_event
    area_server_status += server_status * time_since_last_event


# -----------------------------
# Arrival
# -----------------------------
def arrive():
    global num_in_q, server_status, total_of_delays
    global num_custs_delayed, time_arrival

    time_next_event[1] = sim_time + expon(mean_interarrival)

    if server_status == BUSY:
        num_in_q += 1

        if num_in_q > Q_LIMIT:
            outfile.write(f"\nOverflow at time {sim_time}")
            exit(2)

        time_arrival.append(sim_time)

    else:
        delay = 0.0
        total_of_delays += delay

        num_custs_delayed += 1
        server_status = BUSY

        time_next_event[2] = sim_time + expon(mean_service)


# -----------------------------
# Departure
# -----------------------------
def depart():
    global num_in_q, server_status, total_of_delays
    global num_custs_delayed, time_arrival

    if num_in_q == 0:
        server_status = IDLE
        time_next_event[2] = float('inf')

    else:
        num_in_q -= 1

        delay = sim_time - time_arrival.pop(0)
        total_of_delays += delay

        num_custs_delayed += 1

        time_next_event[2] = sim_time + expon(mean_service)


# -----------------------------
# Report
# -----------------------------
def report():
    outfile.write("\n\nSingle-server queueing system\n\n")
    outfile.write(f"Mean interarrival time: {mean_interarrival:.3f}\n")
    outfile.write(f"Mean service time: {mean_service:.3f}\n")
    outfile.write(f"Number of customers: {num_delays_required}\n\n")

    outfile.write(f"Average delay in queue: {total_of_delays / num_custs_delayed:.3f}\n")
    outfile.write(f"Average number in queue: {area_num_in_q / sim_time:.3f}\n")
    outfile.write(f"Server utilization: {area_server_status / sim_time:.3f}\n")
    outfile.write(f"Time simulation ended: {sim_time:.3f}\n")


# -----------------------------
# Main
# -----------------------------
def main():
    global mean_interarrival, mean_service, num_delays_required
    global infile, outfile

    infile = open("mm1.in", "r")
    outfile = open("mm1.out", "w")

    # Read input
    data = infile.readline().split()
    mean_interarrival = float(data[0])
    mean_service = float(data[1])
    num_delays_required = int(data[2])

    initialize()

    while num_custs_delayed < num_delays_required:
        timing()
        update_time_avg_stats()

        if next_event_type == 1:
            arrive()
        elif next_event_type == 2:
            depart()

    report()

    infile.close()
    outfile.close()


# -----------------------------
# Run
# -----------------------------
if __name__ == "__main__":
    main()