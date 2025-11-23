import heapq
from dataclasses import dataclass
from typing import Optional, Any, Tuple, List

@dataclass
class Ticket:
    ticket_id: int
    customer_name: str
    issue_description: str
    priority: int  # 1 is highest urgency

    def __repr__(self):
        return f"Ticket(ID={self.ticket_id}, Name={self.customer_name}, Priority={self.priority})"

class Node:
    def __init__(self, ticket: Ticket):
        self.ticket = ticket
        self.next: Optional['Node'] = None

class TicketList:
    def __init__(self):
        self.head: Optional[Node] = None
        self.tail: Optional[Node] = None
        self.size = 0

    def insert_ticket(self, ticket: Ticket):
        """Insert at tail to preserve arrival order."""
        node = Node(ticket)
        if not self.head:
            self.head = node
            self.tail = node
        else:
            assert self.tail is not None
            self.tail.next = node
            self.tail = node
        self.size += 1
        print(f"[TicketList] Inserted: {ticket}")

    def delete_ticket(self, ticket_id: int) -> Optional[Ticket]:
        """Delete ticket by ID; return deleted Ticket or None if not found."""
        prev = None
        curr = self.head
        while curr:
            if curr.ticket.ticket_id == ticket_id:
                deleted = curr.ticket
                if prev:
                    prev.next = curr.next
                else:
                    self.head = curr.next
                if curr is self.tail:
                    self.tail = prev
                self.size -= 1
                print(f"[TicketList] Deleted: {deleted}")
                return deleted
            prev = curr
            curr = curr.next
        print(f"[TicketList] Delete failed: no ticket with ID {ticket_id}")
        return None

    def retrieve_ticket(self, ticket_id: int) -> Optional[Ticket]:
        curr = self.head
        while curr:
            if curr.ticket.ticket_id == ticket_id:
                print(f"[TicketList] Retrieved: {curr.ticket}")
                return curr.ticket
            curr = curr.next
        print(f"[TicketList] Retrieve failed: no ticket with ID {ticket_id}")
        return None

    def to_list(self) -> List[Ticket]:
        out = []
        curr = self.head
        while curr:
            out.append(curr.ticket)
            curr = curr.next
        return out

    def __repr__(self):
        return "->".join(str(t) for t in self.to_list()) or "Empty"

class UndoStack:
    """Keep a stack of operations to allow undo."""
    def __init__(self):
        self.stack: List[Tuple[str, Any]] = []

    def push(self, action: Tuple[str, Any]):
        self.stack.append(action)
        print(f"[UndoStack] Pushed: {action}")

    def pop(self) -> Optional[Tuple[str, Any]]:
        if self.stack:
            action = self.stack.pop()
            print(f"[UndoStack] Popped: {action}")
            return action
        print("[UndoStack] Pop failed: empty")
        return None

    def is_empty(self) -> bool:
        return len(self.stack) == 0

class CircularQueue:
    def __init__(self, capacity=10):
        self.capacity = max(1, capacity)
        self.data = [None] * self.capacity
        self.front = 0
        self.count = 0

    def enqueue(self, item):
        if self.count == self.capacity:
            self._resize(self.capacity * 2)
        idx = (self.front + self.count) % self.capacity
        self.data[idx] = item
        self.count += 1
        print(f"[CircularQueue] Enqueued: {item}")

    def dequeue(self):
        if self.count == 0:
            print("[CircularQueue] Dequeue failed: empty")
            return None
        item = self.data[self.front]
        self.data[self.front] = None
        self.front = (self.front + 1) % self.capacity
        self.count -= 1
        print(f"[CircularQueue] Dequeued: {item}")
        return item

    def is_empty(self):
        return self.count == 0

    def _resize(self, new_cap):
        new_data = [None] * new_cap
        for i in range(self.count):
            new_data[i] = self.data[(self.front + i) % self.capacity]
        self.data = new_data
        self.front = 0
        self.capacity = new_cap
        print(f"[CircularQueue] Resized to {new_cap}")

    def __repr__(self):
        items = [str(self.data[(self.front + i) % self.capacity]) for i in range(self.count)]
        return "CircularQueue(" + ", ".join(items) + ")"

class PolyNode:
    def __init__(self, coeff: int, exp: int):
        self.coeff = coeff
        self.exp = exp
        self.next: Optional['PolyNode'] = None

class Polynomial:
    """Polynomial represented as linked list sorted by decreasing exponent."""
    def __init__(self):
        self.head: Optional[PolyNode] = None

    def add_term(self, coeff: int, exp: int):
        if coeff == 0:
            return
        new_node = PolyNode(coeff, exp)
        if not self.head or exp > self.head.exp:
            new_node.next = self.head
            self.head = new_node
            return
        prev = None
        curr = self.head
        while curr and curr.exp >= exp:
            if curr.exp == exp:
                curr.coeff += coeff
                if curr.coeff == 0:
                    # remove node
                    if prev:
                        prev.next = curr.next
                    else:
                        self.head = curr.next
                return
            prev = curr
            curr = curr.next
        new_node.next = curr
        if prev:
            prev.next = new_node
        else:
            self.head = new_node

    def to_list(self):
        out = []
        curr = self.head
        while curr:
            out.append((curr.coeff, curr.exp))
            curr = curr.next
        return out

    def __repr__(self):
        if not self.head:
            return "0"
        parts = []
        curr = self.head
        while curr:
            parts.append(f"{curr.coeff}x^{curr.exp}")
            curr = curr.next
        return " + ".join(parts)

    @staticmethod
    def compare(poly1: 'Polynomial', poly2: 'Polynomial') -> int:
        """
        Compare two polynomials:
         - return 0 if equal
         - return 1 if poly1 > poly2 (lexicographically by highest exponent then coeff)
         - return -1 if poly1 < poly2
        """
        n1 = poly1.head
        n2 = poly2.head
        while n1 and n2:
            if n1.exp != n2.exp:
                return 1 if n1.exp > n2.exp else -1
            if n1.coeff != n2.coeff:
                return 1 if n1.coeff > n2.coeff else -1
            n1 = n1.next
            n2 = n2.next
        if n1 and not n2:
            return 1
        if n2 and not n1:
            return -1
        return 0

class CustomerSupportSystem:
    def __init__(self):
        self.ticket_list = TicketList()
        self.undo_stack = UndoStack()
        self.priority_heap: List[Tuple[int, int, Ticket]] = []  
        self.circular_queue = CircularQueue(capacity=10)
        self.ticket_map = {}

    def add_ticket_record(self, ticket: Ticket):
        """Add to linked list; push inverse action to undo stack; add to ticket_map."""
        self.ticket_list.insert_ticket(ticket)
        self.ticket_map[ticket.ticket_id] = ticket
        
        self.undo_stack.push(("insert", ticket.ticket_id))
        
        heapq.heappush(self.priority_heap, (ticket.priority, ticket.ticket_id, ticket))
        
        self.circular_queue.enqueue(ticket)
        print(f"[System] Added ticket {ticket}")

    def delete_ticket(self, ticket_id: int):
        """Delete from linked list; record for undo; remove from ticket_map and lazy-remove in heap/queue."""
        
        ticket = self.ticket_list.retrieve_ticket(ticket_id)
        if not ticket:
            print(f"[System] Delete failed: ticket {ticket_id} not found.")
            return False
        
        deleted_ticket = self.ticket_list.delete_ticket(ticket_id)
        if deleted_ticket:
            self.undo_stack.push(("delete", deleted_ticket))
            if ticket_id in self.ticket_map:
                del self.ticket_map[ticket_id]
            
            print(f"[System] Deleted ticket ID {ticket_id} and recorded undo.")
            return True
        return False

    def retrieve_ticket(self, ticket_id: int) -> Optional[Ticket]:
        return self.ticket_list.retrieve_ticket(ticket_id)

    # ---- Undo operation ----
    def undo_ticket_operation(self):
        """Undo the most recent ticket operation."""
        action = self.undo_stack.pop()
        if not action:
            print("[System] Nothing to undo.")
            return False
        kind = action[0]
        if kind == "insert":
            
            ticket_id = action[1]
            
            deleted = self.ticket_list.delete_ticket(ticket_id)
            if deleted and ticket_id in self.ticket_map:
                del self.ticket_map[ticket_id]
            print(f"[System] Undid insertion of ticket ID {ticket_id}.")
            return True
        elif kind == "delete":
            ticket: Ticket = action[1]
            self.ticket_list.insert_ticket(ticket)
            self.ticket_map[ticket.ticket_id] = ticket
            heapq.heappush(self.priority_heap, (ticket.priority, ticket.ticket_id, ticket))
            self.circular_queue.enqueue(ticket)
            print(f"[System] Undid deletion; restored {ticket}")
            return True
        else:
            print(f"[System] Unknown undo action: {action}")
            return False

    
    def process_priority_tickets(self, k: Optional[int] = None):
        """
        Dequeue from priority queue and 'process' tickets in priority order.
        k: optional number of tickets to process; if None, process all.
        """
        processed = []
        
        while self.priority_heap and (k is None or len(processed) < k):
            prio, tid, ticket = heapq.heappop(self.priority_heap)
            if tid not in self.ticket_map:
                
                print(f"[Priority] Skipping removed ticket ID {tid}")
                continue
            
            processed.append(ticket)
            print(f"[Priority] Processing {ticket}")
            
            self.ticket_list.delete_ticket(tid)
            if tid in self.ticket_map:
                del self.ticket_map[tid]
            
            self.undo_stack.push(("delete", ticket))
        return processed

    
    def process_round_robin_tickets(self, time_slices: int = 1):
        """
        Simulate round-robin processing.
        - Each dequeue simulates a time slice used to handle part of the ticket.
        - If ticket still needs more work, re-enqueue it (for real usage, you'd track remaining work).
        For demo: we simply process each ticket once per call and remove it.
        """
        processed = []
        for _ in range(time_slices):
            if self.circular_queue.is_empty():
                break
            ticket = self.circular_queue.dequeue()
            
            if ticket.ticket_id not in self.ticket_map:
                print(f"[RoundRobin] Skipping already resolved ticket {ticket.ticket_id}")
                continue
            
            processed.append(ticket)
            print(f"[RoundRobin] Processing (one slice): {ticket}")
            
            self.ticket_list.delete_ticket(ticket.ticket_id)
            if ticket.ticket_id in self.ticket_map:
                del self.ticket_map[ticket.ticket_id]
            
            self.undo_stack.push(("delete", ticket))
        return processed

    def compare_billing_history(self, p1: Polynomial, p2: Polynomial) -> int:
        """
        Compare two Polynomial billing histories.
        Returns: 0 if equal, 1 if p1>p2, -1 if p1<p2
        """
        result = Polynomial.compare(p1, p2)
        if result == 0:
            print("[Billing] Billing histories are equal.")
        elif result == 1:
            print("[Billing] First billing record is greater.")
        else:
            print("[Billing] Second billing record is greater.")
        return result

    
    def list_all_tickets(self):
        return self.ticket_list.to_list()

def demo():
    sys = CustomerSupportSystem()

    # Add some tickets
    t1 = Ticket(101, "Alice", "Cannot login", 2)
    t2 = Ticket(102, "Bob", "Payment failed", 1)    
    t3 = Ticket(103, "Carol", "Feature request", 3)
    t4 = Ticket(104, "Dave", "App crash", 1)        

    sys.add_ticket_record(t1)
    sys.add_ticket_record(t2)
    sys.add_ticket_record(t3)
    sys.add_ticket_record(t4)

    print("\n[State] All tickets in linked list:")
    print(sys.list_all_tickets())

    # Retrieve
    sys.retrieve_ticket(102)

    # Delete a ticket
    sys.delete_ticket(103)

    # Undo last operation 
    sys.undo_ticket_operation()

    # Process priority tickets 
    processed_priority = sys.process_priority_tickets(k=2)
    print("\n[Result] Processed (priority):", processed_priority)

    # Round robin: enqueue leftovers were already enqueued when added - process 2 time slices
    rr_processed = sys.process_round_robin_tickets(time_slices=3)
    print("\n[Result] Round-robin processed:", rr_processed)

    
    pA = Polynomial()
    pA.add_term(200, 2)   # 200x^2
    pA.add_term(50, 1)
    pA.add_term(10, 0)

    pB = Polynomial()
    pB.add_term(200, 2)
    pB.add_term(40, 1)
    pB.add_term(10, 0)

    print("\n[Billing] pA:", pA)
    print("[Billing] pB:", pB)
    cmp = sys.compare_billing_history(pA, pB)
    print("[Billing] compare result:", cmp)

if __name__ == "__main__":
    demo()
