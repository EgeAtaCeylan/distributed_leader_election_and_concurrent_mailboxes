# Concurrent Multi-Set Mailboxes & Distributed Leader Election

![Python](https://img.shields.io/badge/Python-3.x-blue)
![Topic](https://img.shields.io/badge/Topic-Concurrency%20%7C%20Leader%20Election-orange)

## 📌 Overview

This project simulates a message-passing distributed program using a shared-memory, multi-threaded Python program.

The project has two main parts:

1. **Concurrent Multi-Set Implementation (`ConSet.py`)**  
   A thread-safe multi-set implemented using a linked-list structure and Python locks. It is used to simulate unordered process mailboxes.

2. **Distributed Leader Election Simulation (`Leader.py`)**  
   A multi-threaded leader election protocol where each thread represents a distributed node. Nodes exchange randomly generated values through mailbox objects and decide the leader based on the unique maximum value.

---

## 🧠 Core Idea

In a real distributed system, each process communicates by sending messages to other processes. In this project, that behavior is simulated using Python threads:

- Each **thread** represents a distributed node.
- Each node has a **mailbox**.
- A mailbox is implemented as a concurrent multi-set.
- Nodes send messages by inserting values into every node's mailbox.
- Nodes receive messages by removing elements from their own mailbox.
- The node with the **unique maximum proposed value** becomes the leader.

---

## 🗂️ Project Structure

```text
./
├── ConSet.py                # Concurrent multi-set implementation used as process mailboxes
├── Leader.py                # Multi-threaded distributed leader election simulation
```

---

## ⚙️ Technologies Used

- **Python 3**
- **threading.Thread** for simulating distributed nodes
- **threading.Lock** for protecting shared mailbox operations
- **threading.Barrier** for synchronizing leader election rounds
- **Linked-list based multi-set** for mailbox storage

---

## 🔗 Concurrent Multi-Set Design

`ConSet.py` implements a concurrent multi-set using a linked-list structure.

### Main Components

| Component | Purpose |
|---|---|
| `Element` | Stores a node/message identifier and its value |
| `Node` | Linked-list node wrapper around an `Element` |
| `ConSet` | Thread-safe multi-set used as a mailbox |
| `add()` | Inserts a new element into the mailbox |
| `remove()` | Blocks until an element exists, then removes and returns one element |
| `listLock` | Protects add/remove operations from concurrent access conflicts |

### Why a Multi-Set?

The assignment models communication channels similar to unordered reliable UDP-style channels:

- Messages are not ordered.
- Messages are not lost.
- Messages are not duplicated by the channel.
- Multiple messages with the same value may exist.

Because duplicate values are allowed, the mailbox is implemented as a **multi-set**, not a normal set.

---

## 🗳️ Leader Election Algorithm

`Leader.py` creates multiple threads, where each thread acts as a distributed node.

Each round works as follows:

1. Every node generates a random value.
2. Each node sends its `(node_id, generated_value)` message to every mailbox.
3. Each node reads exactly `n` messages from its own mailbox.
4. Each node finds the maximum proposed value.
5. If the maximum value is unique, the corresponding node is elected as leader.
6. If multiple nodes share the maximum value, all nodes move to the next round.

---

## 🔄 Round Synchronization

Leader election may require multiple rounds when there is a tie for the maximum value.

To prevent messages from different rounds from mixing together, the program uses:

```python
threading.Barrier(numNodes)
```

At the end of each round, every node waits at the barrier before any node can continue to the next round. This ensures that all nodes finish reading the current round's messages before new round messages are inserted.

---

## 🧩 Architecture Flow

```mermaid
flowchart TD
    A[Start Leader.py] --> B[Create one ConSet mailbox per node]
    B --> C[Create one thread per node]
    C --> D[Each node proposes a random value]
    D --> E[Each node sends message to all mailboxes]
    E --> F[Each node removes n messages from own mailbox]
    F --> G[Find maximum proposed value]
    G --> H{Is maximum unique?}
    H -- Yes --> I[Elect node with maximum value as leader]
    H -- No --> J[Wait at barrier]
    J --> D
    I --> K[All threads terminate]
```

---

## ▶️ How to Run

From the directory, run:

```bash
python3 Leader.py
```

The number of nodes is controlled by the global variable in `Leader.py`:

```python
numNodes = 3
```

You can change this value to simulate a different number of distributed nodes.

---

## 🖥️ Example Output

Because the algorithm uses random values, the output changes between runs.

```text
Node  0  proposes value  7  for round  1 .
Node  1  proposes value  4  for round  1 .
Node  2  proposes value  9  for round  1 .
Node  0  decided  2  as the leader.
Node  1  decided  2  as the leader.
Node  2  decided  2  as the leader.
```

If the maximum value is tied, the nodes continue to another round:

```text
Node  0  could not decide on the leader and moves on to the round  2 .
Node  1  could not decide on the leader and moves on to the round  2 .
Node  2  could not decide on the leader and moves on to the round  2 .
```

---

## 📄 Files Explained

### `ConSet.py`

Contains the linked-list based concurrent multi-set implementation. It supports adding elements and blocking removal. The lock around mailbox operations ensures that multiple threads do not corrupt the linked-list structure while sending or receiving messages.

### `Leader.py`

Contains the leader election simulation. It initializes mailboxes, starts one thread per node, sends messages to all nodes, reads messages from the current node's mailbox, and decides the leader when a unique maximum value exists.

---

## ✅ Assignment Concepts Demonstrated

- Shared-memory simulation of message-passing systems
- Thread-based process simulation
- Concurrent data structure design
- Lock-based synchronization
- Blocking remove operation
- Multi-set mailbox abstraction
- Distributed leader election
- Barrier-based round synchronization
- Handling ties through repeated election rounds

---

## 👤 Author

**Ege Ata Ceylan**
