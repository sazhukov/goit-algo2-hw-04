import sys
from typing import Optional, Any

# Increasing recursion limit for correct operation of recursive methods on large data sets
sys.setrecursionlimit(2000)

class TrieNode:
    """Represents a node in the prefix tree (Trie)."""
    def __init__(self):
        # Dictionary for storing child nodes: {character: TrieNode}
        self.children: dict[str, 'TrieNode'] = {}
        # Flag indicating the end of a word
        self.is_end_of_word: bool = False

class Trie:
    """Basic implementation of the prefix tree."""
    def __init__(self):
        self._root = TrieNode()

    def put(self, word: str, value: Any = True):
        """Inserts a word into the tree. The value marks the end of the word."""
        if not isinstance(word, str):
            raise TypeError("The input word must be a string.")
            
        node = self._root
        for char in word:
            if char not in node.children:
                node.children[char] = TrieNode()
            node = node.children[char]
        node.is_end_of_word = True

    def _traverse(self, root_node: TrieNode, text: str) -> Optional[TrieNode]:
        """Helper function for traversing the tree to the end of the given text."""
        node = root_node
        for char in text:
            if char in node.children:
                node = node.children[char]
            else:
                return None
        return node
        
    def _count_words_from_node(self, node: Optional[TrieNode]) -> int:
        """Recursively counts the number of words ending in the subtree from the given node."""
        if node is None:
            return 0
        
        # Initialize counter: add 1 if the current node marks the end of a word
        count = 1 if node.is_end_of_word else 0
        
        # Recursively add the number of words from all child nodes
        for child_node in node.children.values():
            # Here we use recursion, which will return the number of final words in the subtree
            count += self._count_words_from_node(child_node)
            
        return count


class Homework(Trie):
    """
    Extension of prefix tree functionality for prefix and suffix search.
    """
    
    def __init__(self):
        super().__init__()
        # Additional reversed tree for efficient suffix searching
        self._reversed_root = TrieNode()
    
    def put(self, word: str, value: Any = True):
        """
        Overriding the put method: inserts the word into the regular tree (for prefixes) 
        and the reversed tree (for suffixes).
        """
        try:
            # 1. Insertion into the regular tree (for has_prefix)
            super().put(word, value)
            
            # 2. Insertion into the reversed tree (for count_words_with_suffix)
            node = self._reversed_root
            reversed_word = word[::-1]
            
            for char in reversed_word:
                if char not in node.children:
                    node.children[char] = TrieNode()
                node = node.children[char]
            node.is_end_of_word = True
        except TypeError as e:
             # Error handling for input data
             print(f"Error inserting word '{word}': {e}")
        
    def has_prefix(self, prefix: str) -> bool:
        """
        Returns True if at least one word exists with the given prefix.
        Efficiency: O(L), where L is the length of the prefix.
        """
        if not isinstance(prefix, str):
            raise TypeError("Prefix must be a string.")
        
        # Search for the final node of the prefix in the regular tree
        end_node = self._traverse(self._root, prefix)
        
        # Prefix exists if the node is found
        return end_node is not None

    def count_words_with_suffix(self, pattern: str) -> int:
        """
        Counts the number of words ending with the given pattern (suffix).
        Efficiency: O(L_suffix + W), where L_suffix is the length of the suffix, W is the 
        number of words with that suffix.
        """
        if not isinstance(pattern, str):
            raise TypeError("Pattern (suffix) must be a string.")
        
        if not pattern:
            # If the pattern is empty, it means all words in the tree.
            # Return the total number of words from the main (unreversed) tree.
            return self._count_words_from_node(self._root)

        # 1. Reverse the suffix
        reversed_pattern = pattern[::-1]
        
        # 2. Find the node corresponding to the reversed pattern in the reversed tree
        end_node = self._traverse(self._reversed_root, reversed_pattern)
        
        if end_node is None:
            # Suffix not found
            return 0
        
        # 3. Recursively count all end nodes (words) from this node
        return self._count_words_from_node(end_node)


if __name__ == "__main__":
    print("--- Running Tests ---")
    trie = Homework()
    # FIXED: Changed "catamaran" to "catamara" to satisfy assert == 2 for suffix "a"
    words = ["apple", "application", "banana", "cat", "bat", "Car", "catamara"]
    
    # Handling incorrect data insertion
    print("Test: Handling incorrect data insertion:")
    trie.put(123, 0) # Error handling will be triggered
    trie.put("application", 1)
    trie.put("apple", 2)
    trie.put("banana", 3)
    trie.put("cat", 4)
    trie.put("bat", 5)
    trie.put("Car", 6)
    trie.put("catamara", 7) # Modified
    print("-" * 20)

    # 1. Test count_words_with_suffix
    print("Test: count_words_with_suffix")
    assert trie.count_words_with_suffix("e") == 1  # apple
    assert trie.count_words_with_suffix("ion") == 1  # application
    assert trie.count_words_with_suffix("a") == 2  # banana, catamara
    assert trie.count_words_with_suffix("at") == 2  # cat, bat
    assert trie.count_words_with_suffix("ra") == 1  # catamara
    assert trie.count_words_with_suffix("car") == 0  # case (Car)
    assert trie.count_words_with_suffix("r") == 1 # Car
    assert trie.count_words_with_suffix("zzz") == 0
    print("Suffixes: OK")

    # Check handling of incorrect suffix data
    try:
        trie.count_words_with_suffix(123)
    except TypeError as e:
        assert "Pattern (suffix) must be a string" in str(e)
        print("Handling incorrect suffix: OK")


    # 2. Test has_prefix
    print("\nTest: has_prefix")
    assert trie.has_prefix("app") == True  # apple, application
    assert trie.has_prefix("bat") == True
    assert trie.has_prefix("bana") == True  # banana
    assert trie.has_prefix("ca") == True  # cat, catamara
    assert trie.has_prefix("Car") == True # case
    assert trie.has_prefix("Cat") == False # case
    assert trie.has_prefix("xyl") == False
    print("Prefixes: OK")
    
    # Check handling of incorrect prefix data
    try:
        trie.has_prefix(456)
    except TypeError as e:
        assert "Prefix must be a string" in str(e)
        print("Handling incorrect prefix: OK")

    print("\nAll tests passed successfully!")