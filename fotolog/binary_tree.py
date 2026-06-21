from abc import ABC, abstractmethod


class TreeADT(ABC):

    @abstractmethod
    def insert(self, value):
        """Insere <value> na Ã¡rvore"""
        pass

    @abstractmethod
    def empty(self):
        """Verifica se a Ã¡rvore estÃ¡ vazia"""
        pass

    @abstractmethod
    def root(self):
        """Retorna o nÃ³ raiz da Ã¡rvore"""
        pass


class BinaryNode:

    def __init__(self, data=None, parent=None, left=None, right=None):
        self._data = data
        self._parent = parent
        self._left = left
        self._right = right

    def empty(self):
        return not self._data

    def data(self):
        return self._data

    def left_node(self):
        return self._left

    def right_node(self):
        return self._right

    def parent_node(self):
        return self._parent

    def set_parent(self, p):
        self._parent = p

    def set_left_node(self, l):
        self._left = l

    def set_right_node(self, r):
        self._right = r

    def set_data(self, d):
        self._data = d

    def has_left_child(self):
        result = False
        if self.left_node():
            result = True
        return result

    def has_right_child(self):
        result = False
        if self.right_node():
            result = True
        return result

    def is_leaf(self):
        return not self.has_left_child() and not self.has_right_child()

    def __repr__(self):
        return self.__str__()

    def __str__(self):
        return self._data.__str__()

    def __eq__(self, other):
        result = False
        if isinstance(other, BinaryNode):
            if self._data == other._data:
                result = True
        return result

    def __ne__(self, other):
        return not self.__eq__(other)

    def __le__(self, other):
        result = False
        if isinstance(other, BinaryNode):
            if self._data <= other._data:
                result = True
        return result

    def __lt__(self, other):
        result = False
        if isinstance(other, BinaryNode):
            if self._data < other._data:
                result = True
        return result


class BinaryTree(TreeADT):

    def __init__(self, data):
        if not data:
            raise ValueError("Data cannot be None or empty")
        self._root = BinaryNode(data)
        self.__qtd_nodes = 1

    def empty(self):
        return not self._root

    def root(self):
        if self.empty():
            raise ValueError("The tree is empty")
        else:
            return self._root

    def minimum(self, root):
        result = root
        while result.left_node():
            result = result.left_node()
        return result

    def min_rec(self, root):
        if not root.left_node():
            return root
        else:
            self.min_rec(root.left_node())

    def maximum(self, root):
        result = root
        while result.right_node():
            result = result.right_node()
        return result

    def max_rec(self, root):
        if not root.right_node():
            return root
        else:
            self.max_rec(root.right_node())

    """def _insert_node(self, node):
        if self.empty():
            self._root = node
            return self._root
        else:
            return self.__insert_children(self._root, node)
"""

    def insert(self, elem):
        node = BinaryNode(elem)
        if self.empty():
            self._root = node
            self.__qtd_nodes += 1
            return self._root
        else:
            return self.__insert_children(self._root, node)

    def __insert_children(self, root: BinaryNode, node):
        if node <= root:
            if not root.has_left_child():  # nÃ£o existe nÃ³ a esquerda (caso base)
                root.set_left_node(node)
                root.left_node().set_parent(root)
                self.__qtd_nodes += 1
                return root.left_node()
            else:
                return self.__insert_children(root.left_node(), node)  # sub-Ã¡rvore esquerda
        else:
            if not root.has_right_child():  # nÃ£o existe nÃ³ a direta (caso base)
                root.set_right_node(node)
                root.right_node().set_parent(root)
                self.__qtd_nodes += 1
                return root.right_node()
            else:
                return self.__insert_children(root.right_node(), node)  # sub-Ã¡rvore direta

    def insert_iterative(self, elem):
        node = BinaryNode(elem)
        if self.empty():
            self._root = node
            self.__qtd_nodes += 1
            return self._root

        current = self._root
        parent = None
        while current:
            parent = current
            if node <= current:
                current = current.left_node()
            else:
                current = current.right_node()

        node.set_parent(parent)
        if node <= parent:
            parent.set_left_node(node)
        else:
            parent.set_right_node(node)
        self.__qtd_nodes += 1
        return node

    def get_node_level(self, node):
        level = 0
        current = node
        while current.parent_node():
            current = current.parent_node()
            level += 1
        return level

    def search(self, value: int):
        node = BinaryNode(value)
        if not self.empty():
            return self.__search_children(self._root, node)
        else:
            return False, node, None

    def __search_children(self, root, node, level=0):
        if not root:
            return False, node, None
        if root == node:
            return True, root, level
        elif node < root:
            return self.__search_children(root.left_node(), node, level + 1)
        else:
            return self.__search_children(root.right_node(), node, level + 1)

    def search_iterative(self, value: int):
        node = BinaryNode(value)
        root = self._root
        while root and root != node:
            if node < root:
                root = root.left_node()
            else:
                root = root.right_node()

        if root:
            return True, root
        else:
            return False, node

    def successor(self, node):
        belongs, n = self.search_iterative(node.data())
        if belongs:
            if n.right_node():
                return self.minimum(n.right_node())
            else:
                return n
        else:
            return None

    def predecessor(self, node):
        belongs, n = self.search_iterative(node.data())
        if belongs:
            if n.left_node():
                return self.maximum(n.left_node())
            else:
                return n
        else:
            return None

    def delete(self, value):
        belongs, z = self.search_iterative(value)
        if belongs:
            if not z.has_left_child() or not z.has_right_child():
                y = z
            else:
                y = self.successor(z)

            if y.left_node():
                x = y.left_node()
            else:
                x = y.right_node()

            if x:
                x.set_parent(y.parent_node())

            if not y.parent_node():
                self._root = x
            elif y == y.parent_node().left_node():
                y.parent_node().set_left_node(x)
            else:
                y.parent_node().set_right_node(x)

            if y != z:
                z.set_data(y.data())

            self.__qtd_nodes -= 1
            return y
        else:
            return None

    def delete_subtree(self, value):
        belongs, n = self.search(value)
        if belongs:
            l = list()
            stl = self.__in_order(n, l)
            if n.parent_node():
                if n.parent_node().left_node() == n:
                    n.parent_node().set_left_node(None)
                else:
                    n.parent_node().set_right_node(None)
            else:
                self._root = None
            self.__qtd_nodes = self.__qtd_nodes - len(stl)

    def traversal(self, in_order=True, pre_order=False, post_order=False):
        result = list()
        if in_order:
            in_order_list = list()
            result.append(self.__in_order(self._root, in_order_list))
        else:
            result.append(None)

        if pre_order:
            pre_order_list = list()
            result.append(self.__pre_order(self._root, pre_order_list))
        else:
            result.append(None)

        if post_order:
            post_order_list = list()
            result.append(self.__post_order(self._root, post_order_list))
        else:
            result.append(None)

        return result

    def __in_order(self, root, lista):
        if not root:
            return
        self.__in_order(root.left_node(), lista)
        lista.append(root)
        self.__in_order(root.right_node(), lista)
        return lista

    def __pre_order(self, root, lista):
        if not root:
            return
        lista.append(root)
        self.__pre_order(root._left, lista)
        self.__pre_order(root._right, lista)
        return lista

    def __post_order(self, root, lista):
        if not root:
            return
        self.__post_order(root._left, lista)
        self.__post_order(root._right, lista)
        lista.append(root)
        return lista

    def print_binary_tree(self):
        if self._root:
            print(self.traversal(False, True, False)[1])

    def __len__(self):
        return len(self.__in_order(self._root))

    # return self.__qtd_nodes

    def number_of_left_leaves(self):
        if self.empty():
            return 0
        nodes = self.traversal()
        left_leaves = [node for node in nodes[0] if node.has_left_child() and node.left_node().is_leaf()]
        return len(left_leaves)

    def number_of_left_leaves_2(self):
        if self.empty():
            return 0
        return self.__number_of_left_leaves(self._root)

    def __number_of_left_leaves(self, node):
        if not node:
            return 0

        count = 0
        if node.has_left_child() and node.left_node().is_leaf():
            count += 1

        count += self.__number_of_left_leaves(node.left_node())
        count += self.__number_of_left_leaves(node.right_node())

        return count

    def brothers(self, v1, v2):
        v1_exists, node1, depth_v1 = self.search(v1)
        v2_exists, node2, depth_v2 = self.search(v2)
        result = False
        if node1 != node2:
            pass

    def cousins(self, v1, v2):
        v1_exists, node1, depth_v1 = self.search(v1)
        v2_exists, node2, depth_v2 = self.search(v2)
        result = False
        if v1_exists and v2_exists and depth_v1 == depth_v2:
            pai_n1 = node1.parent_node()
            pai_n2 = node2.parent_node()
            if pai_n1 != pai_n2 and \
                    pai_n1.parent_node() == pai_n2.parent_node():
                result = True
        return result

    def mirror(self):
        my_nodes = self.__pre_order(self.root(), [])
        for node in my_nodes:
            node.left_node, node.right_node = node.right_node, node.left_node

    def __in_order_with_depth(self, root, lista):
        if not root:
            return
        self.__in_order_with_depth(root.left_node(), lista)
        lista.append((root, self.get_node_level(root)))
        self.__in_order_with_depth(root.right_node(), lista)
        return lista

    def longest_path_values(self):
        nodes_depth = self.__in_order_with_depth(self._root, [])
        max_level = -1
        node = None
        for n, depth in nodes_depth:
            if depth > max_level:
                max_level = depth
                node = n
        # max_level = max(depth for node, depth in nodes_depth)
        # deepest = next(node for node, depth in nodes_depth if depth == max_level)
        result = []
        while node:
            result.append(node.data())
            node = node.parent_node()
        return result.reverse()  # caminho inverso!

    def in_order_iterative(self):
        stack = []
        result = []
        visited_nodes = self.__qtd_nodes
        if self._root:
            node = self._root
            stack.append(node)
            while visited_nodes > 0:
                topo = stack[-1]
                while topo.has_left_child() and not topo.left_node() in result:
                    stack.append(stack[-1].left_node())
                    topo = stack[-1]
                result.append(stack.pop())
                visited_nodes -= 1
                if result[-1].has_right_child():
                    stack.append(result[-1].right_node())
        return result

class Photo:

    def __init__(self, timestamp, path, tags:list=None, rating:int=None):
        self._timestamp = timestamp
        self._path = path
        self._tags = tags
        self._rating = rating

    def __le__(self, other):
        result = False
        if isinstance(other, Photo):
            result = self._timestamp <= other._timestamp
        return result

    def __gt__(self, other):
        result = False
        if isinstance(other, Photo):
            result = self._timestamp > other._timestamp
        return result

    def __eq__(self, other):
        result = False
        if isinstance(other, Photo):
            result = self._timestamp == other._timestamp and self._path == other._path
        return result

    def __repr__(self):
        return self.__str__()

    def __str__(self):
        return f'{self._timestamp} {self._path}'

class Catalog:

    def __init__(self, photo:Photo):
        self._index = BinaryTree(photo)

    def add(self, photo:Photo):
        self._index.insert(photo)

    def remove(self, photo:Photo):
        self._index.delete(photo)

    def __repr__(self):
        return self.__str__()

    def __str__(self):
        return self._index.in_order_iterative().__str__()


if __name__ == '__main__':
    p1 = Photo(1, "/home/user/Pictures/1.jpg", ["natureza", "natureza2"], 5)
    p2 = Photo(2, "/home/user/Pictures/2.jpg", ["natureza", "natureza2"], 4)
    p3 = Photo(3, "/home/user/Pictures/3.jpg", ["natureza", "natureza2"], 3)
    p4 = Photo(4, "/home/user/Pictures/4.jpg", ["natureza", "natureza2"], 2)

    c = Catalog(p3)
    c.add(p4)
    c.add(p1)
    c.add(p2)
    print(c)
    #c.remove(p2)
    c.remove(Photo(2, "/home/user/Pictures/2.jpg", ["natureza", "natureza2"], 4))
    print(c)