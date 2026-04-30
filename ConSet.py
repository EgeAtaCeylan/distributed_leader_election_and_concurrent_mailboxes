# Python's threading library is used to protect the shared linked-list mailbox
# from concurrent access by multiple simulated distributed nodes.
import threading


class Element():
    """
    Represents the value stored inside the concurrent multi-set.

    In the leader election simulation, each Element behaves like a message:
    - id    -> the node that generated the message
    - value -> the randomly generated proposal value
    """
    def __init__(self, currId, value) -> None:
        self.id = currId
        self.value = value


class Node():
    """
    Linked-list node used internally by ConSet.

    Each Node wraps an Element and stores a pointer to the next node in the list.
    """
    def __init__(self, newElement: Element) -> None:
        self.id = newElement.id
        self.value = newElement.value
        self.nextNode = None

    def set_next(self, nextNode) -> None:
        """Updates the next pointer of the current linked-list node."""
        self.nextNode = nextNode


class ConSet:
    """
    Concurrent multi-set implementation used as a mailbox.

    The data structure is backed by a linked list. A lock is used around add and
    remove operations so that only one thread can modify the linked-list structure
    at a time.
    """
    def __init__(self):
        # The list starts with a negative-infinity sentinel node followed by a
        # positive-infinity sentinel node. The negative-infinity head is also used
        # to represent an empty mailbox.
        self.head = Node(Element(-1, float('-inf')))
        self.head.set_next(Node(Element(-1, float('inf'))))

        # Single coarse-grained lock protecting all linked-list updates.
        self.listLock = threading.Lock()

    def set_head(self, newHead) -> None:
        """Replaces the head pointer of the linked list."""
        self.head = newHead

    def get_size(self) -> int():
        """
        Counts the number of real elements currently stored in the multi-set.

        This method was mainly used for debugging and for detecting the edge case
        where remove() deletes the only real element in the list.
        """
        if (self.head.value == float('-inf')):
            return 0
        else:
            elementCount = 0
            curr = self.head

            # Count nodes until the positive-infinity sentinel is reached.
            while (curr.value != float('inf')):
                # print("Inside counting loop: ", curr.key)
                curr = curr.nextNode
                elementCount += 1

            return elementCount

    def add(self, newElement: Element) -> None:
        """
        Adds a new element to the multi-set.

        The method allows duplicate values, which is required because a mailbox is
        a multi-set rather than a normal set. The lock protects the list while the
        new node is inserted.
        """
        pred = Node(Element(-1, float('-inf')))
        curr = Node(Element(-1, float('-inf')))
        key = newElement.value

        # Only one thread can insert into this mailbox at a time.
        self.listLock.acquire()
        try:
            pred = self.head
            curr = pred.nextNode

            # If the list is empty, replace the negative-infinity sentinel head
            # with the newly inserted node and keep the positive-infinity tail.
            if (pred.value == float('-inf')):
                newNode = Node(newElement)
                newNode.set_next(curr)
                self.set_head(newNode)

            else:
                # Move forward until the correct insertion point is found.
                # Duplicates are allowed, so equal values do not block insertion.
                while (curr.value < key):
                    pred = curr
                    curr = curr.nextNode

                # Insert the new node between pred and curr.
                newNode = Node(newElement)
                newNode.set_next(curr)
                pred.set_next(newNode)

        finally:
            # Always release the lock, even if an exception occurs during insert.
            self.listLock.release()

    def remove(self):
        """
        Removes and returns one element from the multi-set.

        The assignment requires remove() to be blocking. If the mailbox is empty,
        the method waits until another thread inserts an element.
        """
        # Busy-wait while the mailbox is empty. The negative-infinity head is used
        # as the empty-list marker.
        while (self.head.value == float('-inf')):
            wait = 1

        # Once an element exists, lock the list before removing from the head.
        self.listLock.acquire()
        try:
            # If there is only one real element, reset the list back to the empty
            # sentinel structure after removing it.
            if (self.get_size() == 1):
                curr = self.head
                self.head = Node(Element(-1, float('-inf')))
                self.head.set_next(Node(Element(-1, float('inf'))))
            else:
                # Otherwise, remove the current head by moving the head pointer to
                # the next node.
                curr = self.head
                newHead = curr.nextNode
                self.set_head(newHead)

        finally:
            # Release the lock and return the removed node/message.
            self.listLock.release()
            return curr

    def printList(self):
        """Prints all values in the linked list. Used for debugging."""
        curr = self.head
        while (curr.nextNode != None):
            print(curr.value)
            curr = curr.nextNode


# TESTING
# The code below was used as a local stress/debug test for ConSet.
# It is commented out so that importing ConSet does not automatically create
# threads or modify a shared test list.
'''
newList = ConSet()


def workThread(value) -> None:
    i = 1
    while(i < 5):
        newList.add(value)
        i += 1

    # newList.printList()


def workThreadDelete() -> None:
    i = 1
    while(i < 5):
        newList.remove()
        i += 1

    # newList.printList()


threads = list()
for index in range(15):
    if(index == 0 or index == 1 or index == 6):
        print("Main    : create and start thread %d.", index)
        x = threading.Thread(target=workThreadDelete, args=())
        threads.append(x)
        x.start()
    else:
        print("Main    : create and start thread %d.", index)
        x = threading.Thread(target=workThread, args=(Element(index, index),))
        threads.append(x)
        x.start()

for index, thread in enumerate(threads):
    print("Main    : before joining thread %d.", index)
    thread.join()
    print("Main    : thread %d done", index)

newList.printList()

print("The size is: ", newList.get_size())
'''
