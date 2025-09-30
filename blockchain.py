import hashlib
import json
import time
import copy

DIFF = "000"

class BlockChain:
    def __init__(self, name):
        self.name = name
        self.blocks = []
        self.pending = []
        self.nodes = set()

        # genesis
        self.create_block(100, "start")

        print(f"{self.name}: Genesis block done")

    def add_node(self, addr):
        self.nodes.add(addr)

    def create_block(self, proof, prev_hash=None):
        block = {
            "id": len(self.blocks) + 1,
            "time": time.time(),
            "txs": self.pending,
            "proof": proof,
            "prev": prev_hash or self.hash(self.blocks[-1])
        }
        self.pending = []
        self.blocks.append(block)
        return block

    def new_tx(self, sender, to, value):
        self.pending.append({"from": sender, "to": to, "val": value})
        return self.blocks[-1]["id"] + 1

    @staticmethod
    def hash(block):
        s = json.dumps(block, sort_keys=True).encode()
        return hashlib.sha256(s).hexdigest()

    def last_block(self):
        return self.blocks[-1]

    def mine(self, last_proof):
        p = 0
        while not self.valid_proof(last_proof, p):
            p += 1
        return p

    def valid_proof(self, last, p):
        guess = f"{last}{p}".encode()
        h = hashlib.sha256(guess).hexdigest()
        return h.startswith(DIFF)

    def check_chain(self, chain):
        prev = chain[0]
        i = 1
        while i < len(chain):
            cur = chain[i]
            if cur["prev"] != self.hash(prev):
                return False
            if not self.valid_proof(prev["proof"], cur["proof"]):
                return False
            prev = cur
            i += 1
        return True

    def resolve(self, neighbors):
        new_chain = None
        my_len = len(self.blocks)

        for chain in neighbors:
            if len(chain) > my_len and self.check_chain(chain):
                my_len = len(chain)
                new_chain = chain

        if new_chain:
            self.blocks = new_chain
            print(f"{self.name}: chain updated")
            return True
        return False


if __name__ == "__main__":
    a = BlockChain("A")
    b = BlockChain("B")

    print("\n--- mining A ---")
    a.new_tx("u1", "u2", 5)
    a.new_tx("0", a.name, 1)
    p = a.mine(a.last_block()["proof"])
    a.create_block(p)
    print("A len:", len(a.blocks))

    print("\n--- mining B ---")
    b.new_tx("u3", "u4", 10)
    b.new_tx("0", b.name, 1)
    p1 = b.mine(b.last_block()["proof"])
    b.create_block(p1)
    print("B len:", len(b.blocks))

    b.new_tx("u4", "u5", 3)
    b.new_tx("0", b.name, 1)
    p2 = b.mine(b.last_block()["proof"])
    b.create_block(p2)
    print("B len:", len(b.blocks))

    print("\n--- consensus ---")
    neigh = [copy.deepcopy(b.blocks)]
    a.resolve(neigh)

    print("A len after:", len(a.blocks))
    print("B len:", len(b.blocks))
