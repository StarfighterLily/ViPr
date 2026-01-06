"""Tests for cellular automata nodes"""

import pytest
from nodes.cellular_automata_nodes import (
    GameOfLifeNode, ElementaryCellularAutomataNode, TotalisticAutomataNode,
    RandomInitGridNode, CAStepCounterNode, CAVisualizerNode
)
from type_system import ArrayType, StringType


class TestGameOfLife:
    """Test Conway's Game of Life implementation"""
    
    def test_still_lifes(self):
        """Test that still lifes remain stable"""
        # Block (2x2 square)
        grid = [
            [1, 1],
            [1, 1]
        ]
        node = GameOfLifeNode(0, 0)

        # Mock input connection with properly wrapped TypedValue
        from type_system import TypedValue, ArrayType
        class MockNode:
            def __init__(self, val):
                self.values = {"value": TypedValue(val, ArrayType())}

        mock_source = MockNode(grid)
        node.input_sockets[0]['connection'] = {
            'source_node': mock_source,
            'source_socket': {'name': 'value'}
        }

        node.compute()
        result = node.values["next_gen"].value if hasattr(node.values["next_gen"], 'value') else node.values["next_gen"]

        # Block should remain unchanged
        assert result == grid
    
    def test_blinker_oscillation(self):
        """Test blinker pattern (period 2)"""
        # Horizontal blinker (vertical line of 3)
        grid = [
            [0, 0, 0, 0, 0],
            [0, 0, 1, 0, 0],
            [0, 0, 1, 0, 0],
            [0, 0, 1, 0, 0],
            [0, 0, 0, 0, 0]
        ]

        node = GameOfLifeNode(0, 0)

        # Properly mock the source node with TypedValue
        from type_system import TypedValue, ArrayType
        class MockNode:
            def __init__(self, val):
                self.values = {"value": TypedValue(val, ArrayType())}

        mock_source = MockNode(grid)
        node.input_sockets[0]['connection'] = {
            'source_node': mock_source,
            'source_socket': {'name': 'value'}
        }

        node.compute()
        result1 = node.values["next_gen"].value if hasattr(node.values["next_gen"], 'value') else node.values["next_gen"]

        # After one generation: vertical line becomes horizontal
        expected = [
            [0, 0, 0, 0, 0],
            [0, 0, 0, 0, 0],
            [0, 1, 1, 1, 0],
            [0, 0, 0, 0, 0],
            [0, 0, 0, 0, 0]
        ]

        assert result1 == expected
    
    def test_empty_grid(self):
        """Test that empty grid stays empty"""
        grid = [[0, 0], [0, 0]]
        node = GameOfLifeNode(0, 0)

        from type_system import TypedValue, ArrayType
        class MockNode:
            def __init__(self, val):
                self.values = {"value": TypedValue(val, ArrayType())}

        mock_source = MockNode(grid)
        node.input_sockets[0]['connection'] = {
            'source_node': mock_source,
            'source_socket': {'name': 'value'}
        }

        node.compute()
        result = node.values["next_gen"].value if hasattr(node.values["next_gen"], 'value') else node.values["next_gen"]

        assert result == grid


class TestElementaryCellularAutomata:
    """Test 1D elementary cellular automata"""
    
    def test_rule_30(self):
        """Test Wolfram's rule 30"""
        state = [0, 0, 1, 0, 0]
        node = ElementaryCellularAutomataNode(0, 0)
        
        class MockNode:
            def __init__(self, val):
                self.values = {"value": val}
        
        mock_state = MockNode(state)
        mock_rule = MockNode(30)
        
        node.input_sockets[0]['connection'] = {
            'source_node': mock_state,
            'source_socket': {'name': 'value'}
        }
        node.input_sockets[1]['connection'] = {
            'source_node': mock_rule,
            'source_socket': {'name': 'value'}
        }
        
        node.compute()
        result = node.values["next_state"].value if hasattr(node.values["next_state"], 'value') else node.values["next_state"]
        
        # Rule 30: neighborhood pattern -> output
        # 111 -> 0, 110 -> 0, 101 -> 0, 100 -> 1, 011 -> 1, 010 -> 1, 001 -> 1, 000 -> 0
        # For center cell (1) with wrapping: left=0, center=1, right=0 -> pattern 010 -> 1
        assert isinstance(result, list)
        assert len(result) == 5
    
    def test_rule_0(self):
        """Test rule 0 (all cells die)"""
        state = [1, 1, 1, 1, 1]
        node = ElementaryCellularAutomataNode(0, 0)
        
        class MockNode:
            def __init__(self, val):
                self.values = {"value": val}
        
        mock_state = MockNode(state)
        mock_rule = MockNode(0)
        
        node.input_sockets[0]['connection'] = {
            'source_node': mock_state,
            'source_socket': {'name': 'value'}
        }
        node.input_sockets[1]['connection'] = {
            'source_node': mock_rule,
            'source_socket': {'name': 'value'}
        }
        
        node.compute()
        result = node.values["next_state"].value if hasattr(node.values["next_state"], 'value') else node.values["next_state"]
        
        # Rule 0 means all outputs are 0
        assert result == [0, 0, 0, 0, 0]


class TestTotalisticAutomata:
    """Test totalistic cellular automata"""
    
    def test_game_of_life_equivalent(self):
        """Test that totalistic with GoL rules matches Game of Life"""
        grid = [
            [0, 0, 0],
            [0, 1, 0],
            [0, 0, 0]
        ]
        
        node = TotalisticAutomataNode(0, 0)
        
        class MockNode:
            def __init__(self, val):
                self.values = {"value": val}
        
        mock_grid = MockNode(grid)
        mock_birth = MockNode("3")
        mock_survival = MockNode("2,3")
        
        node.input_sockets[0]['connection'] = {
            'source_node': mock_grid,
            'source_socket': {'name': 'value'}
        }
        node.input_sockets[1]['connection'] = {
            'source_node': mock_birth,
            'source_socket': {'name': 'value'}
        }
        node.input_sockets[2]['connection'] = {
            'source_node': mock_survival,
            'source_socket': {'name': 'value'}
        }
        
        node.compute()
        result = node.values["next_gen"].value if hasattr(node.values["next_gen"], 'value') else node.values["next_gen"]
        
        # Single cell should die (no neighbors)
        assert result == [[0, 0, 0], [0, 0, 0], [0, 0, 0]]


class TestRandomGrid:
    """Test random grid generation"""
    
    def test_grid_dimensions(self):
        """Test that generated grid has correct dimensions"""
        node = RandomInitGridNode(0, 0)
        
        class MockNode:
            def __init__(self, val):
                self.values = {"value": val}
        
        mock_width = MockNode(10)
        mock_height = MockNode(5)
        mock_density = MockNode(0.5)
        
        node.input_sockets[0]['connection'] = {
            'source_node': mock_width,
            'source_socket': {'name': 'value'}
        }
        node.input_sockets[1]['connection'] = {
            'source_node': mock_height,
            'source_socket': {'name': 'value'}
        }
        node.input_sockets[2]['connection'] = {
            'source_node': mock_density,
            'source_socket': {'name': 'value'}
        }
        
        node.compute()
        result = node.values["grid"].value if hasattr(node.values["grid"], 'value') else node.values["grid"]
        
        assert len(result) == 5
        assert all(len(row) == 10 for row in result)
    
    def test_grid_values_binary(self):
        """Test that grid contains only 0s and 1s"""
        node = RandomInitGridNode(0, 0)
        
        class MockNode:
            def __init__(self, val):
                self.values = {"value": val}
        
        mock_width = MockNode(20)
        mock_height = MockNode(20)
        mock_density = MockNode(0.5)
        
        node.input_sockets[0]['connection'] = {
            'source_node': mock_width,
            'source_socket': {'name': 'value'}
        }
        node.input_sockets[1]['connection'] = {
            'source_node': mock_height,
            'source_socket': {'name': 'value'}
        }
        node.input_sockets[2]['connection'] = {
            'source_node': mock_density,
            'source_socket': {'name': 'value'}
        }
        
        node.compute()
        result = node.values["grid"].value if hasattr(node.values["grid"], 'value') else node.values["grid"]
        
        for row in result:
            for cell in row:
                assert cell in (0, 1)


class TestCAVisualizer:
    """Test cellular automata visualizer"""
    
    def test_basic_visualization(self):
        """Test basic grid visualization"""
        grid = [
            [1, 0, 1],
            [0, 1, 0],
            [1, 1, 0]
        ]
        
        node = CAVisualizerNode(0, 0)
        
        class MockNode:
            def __init__(self, val):
                self.values = {"value": val}
        
        mock_grid = MockNode(grid)
        mock_alive = MockNode("#")
        mock_dead = MockNode(".")
        
        node.input_sockets[0]['connection'] = {
            'source_node': mock_grid,
            'source_socket': {'name': 'value'}
        }
        node.input_sockets[1]['connection'] = {
            'source_node': mock_alive,
            'source_socket': {'name': 'value'}
        }
        node.input_sockets[2]['connection'] = {
            'source_node': mock_dead,
            'source_socket': {'name': 'value'}
        }
        
        node.compute()
        result = node.values["visual"].value if hasattr(node.values["visual"], 'value') else node.values["visual"]
        
        expected = "#.#\n.#.\n##."
        assert result == expected
    
    def test_custom_characters(self):
        """Test visualization with custom characters"""
        grid = [[1, 0], [0, 1]]
        
        node = CAVisualizerNode(0, 0)
        
        class MockNode:
            def __init__(self, val):
                self.values = {"value": val}
        
        mock_grid = MockNode(grid)
        mock_alive = MockNode("O")
        mock_dead = MockNode("-")
        
        node.input_sockets[0]['connection'] = {
            'source_node': mock_grid,
            'source_socket': {'name': 'value'}
        }
        node.input_sockets[1]['connection'] = {
            'source_node': mock_alive,
            'source_socket': {'name': 'value'}
        }
        node.input_sockets[2]['connection'] = {
            'source_node': mock_dead,
            'source_socket': {'name': 'value'}
        }
        
        node.compute()
        result = node.values["visual"].value if hasattr(node.values["visual"], 'value') else node.values["visual"]
        
        expected = "O-\n-O"
        assert result == expected


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
