# threading is used to simulate distributed nodes as concurrent threads.
# random is used by each node to generate its leader-election proposal value.
import threading
import random

from ConSet import ConSet
from ConSet import Element
from ConSet import Node


class Element():
    """
    Message object used by the leader election algorithm.

    Each message stores:
    - id    -> identifier of the node that proposed the value
    - value -> randomly generated proposal value for the current round
    """
    def __init__(self, currId, value) -> None:
        self.id = currId
        self.value = value


# Number of simulated distributed nodes.
numNodes = 3

# Global list of mailboxes. Each node owns one ConSet mailbox.
mailBoxes = list()  # [None] * numNodes

# Barrier keeps all nodes synchronized between rounds so messages from different
# rounds do not get mixed in the same mailbox.
barrier = threading.Barrier(numNodes)

# Lock used only for cleaner console output, so print statements from different
# threads do not overlap too much.
printLock = threading.Lock()

# Initialize one mailbox for each node.
i = 0
while (i < numNodes):
    mailBoxes.append(ConSet())
    i += 1

print("Mail box: ", mailBoxes)




def nodeWork(identifier, n) -> None:
    """
    Work function executed by each simulated node/thread.

    In every round, the node:
    1. Generates a random proposal value.
    2. Sends this value to every node's mailbox, including its own mailbox.
    3. Reads n messages from its own mailbox.
    4. Elects the node with the unique maximum value as leader.
    5. Repeats the round if the maximum value is tied.
    """
    uniqueMax = False
    round = 1

    # Continue running election rounds until a unique maximum value is found.
    while (uniqueMax == False):
        generatedValue = random.randint(n, (n * n))

        # Print the value proposed by this node for the current round.
        printLock.acquire()
        print("Node ", identifier, " proposes value ", generatedValue, " for round ", round, ".")
        printLock.release()

        # Send the proposed value to every mailbox. This simulates broadcasting a
        # message to all distributed nodes.
        i = 0
        while (i < numNodes):
            mailBoxes[i].add(Element(identifier, generatedValue))
            i += 1

        # Read exactly n messages from this node's own mailbox because every node
        # sends one message to every mailbox in each round.
        messageCount = 0
        readMessages = list()
        readValues = list()

        while (messageCount != numNodes):
            currentMessage = mailBoxes[identifier].remove()
            readMessages.append(currentMessage)
            readValues.append(currentMessage.value)

            messageCount += 1

        # Start by assuming the first received message contains the maximum value.
        currentMax = readMessages[0].value
        currentLeader = readMessages[0].id

        # Scan all received messages and find the node with the largest proposal.
        i = 1
        while (i < len(readMessages)):
            currentValue = readMessages[i].value
            if (currentValue > currentMax):
                currentMax = currentValue
                currentLeader = readMessages[i].id
            i += 1

        # Count how many nodes proposed the maximum value. If more than one node
        # has the maximum, the leader cannot be decided in this round.
        i = 0
        maxCount = 0
        while (i < len(readMessages)):
            currentValue = readMessages[i].value
            if (currentValue == currentMax):
                maxCount += 1
            i += 1

        # Print the decision result for this round.
        printLock.acquire()
        if (maxCount == 1):
            uniqueMax = True
            print("Node ", identifier, " decided ", currentLeader, " as the leader.")
        else:
            print("Node ", identifier, " could not decide on the leader and moves on to the round ", round + 1, ".")
   
        printLock.release()

        # Wait for all nodes to finish the current round before any node starts
        # sending messages for the next round.
        barrier.wait()
        round += 1


# Create and start one thread for each simulated node.
threads = list()
for index in range(numNodes):
    x = threading.Thread(target=nodeWork, args=(index, numNodes))
    threads.append(x)
    x.start()

# Main thread waits until all node threads finish leader election.
for index, thread in enumerate(threads):
    thread.join()

# print("Mail box: ", mailBoxes)
