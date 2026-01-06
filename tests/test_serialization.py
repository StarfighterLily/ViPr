"""
Tests for graph serialization and sub-graph functionality
"""

import pytest
import json
import os
import tempfile
import shutil
from execution.serialization import GraphSerializer
from nodes.subgraph_node import SubGraphNode
from nodes.input_nodes import IntegerNode, FloatNode
from nodes.arithmetic_nodes import AddNode
from nodes.output_nodes import DisplayNode
from nodes.registry import get_node_registry


class TestGraphSerializer:
    """Tests for the GraphSerializer class"""
    
    @pytest.fixture
    def serializer(self):
        """Create a serializer with node registry"""
        serializer = GraphSerializer()
        serializer.set_node_registry(get_node_registry())
        return serializer
    
    @pytest.fixture
    def temp_graphs_dir(self):
        """Create a temporary directory for graphs"""
        temp_dir = tempfile.mkdtemp()
        yield temp_dir
        shutil.rmtree(temp_dir)
    
    @pytest.fixture
    def sample_graph(self):
        """Create a sample graph for testing"""
        nodes = [
            IntegerNode(100, 100, value=5),
            IntegerNode(200, 100, value=10),
            AddNode(300, 100),
            DisplayNode(400, 100)
        ]
        
        connections = [
            {
                'source_node': nodes[0],
                'source_socket': nodes[0].output_sockets[0],
                'target_node': nodes[2],
                'target_socket': nodes[2].input_sockets[0]
            },
            {
                'source_node': nodes[1],
                'source_socket': nodes[1].output_sockets[0],
                'target_node': nodes[2],
                'target_socket': nodes[2].input_sockets[1]
            },
            {
                'source_node': nodes[2],
                'source_socket': nodes[2].output_sockets[0],
                'target_node': nodes[3],
                'target_socket': nodes[3].input_sockets[0]
            }
        ]
        
        return nodes, connections
    
    def test_serialize_graph(self, serializer, sample_graph):
        """Test basic graph serialization"""
        nodes, connections = sample_graph
        
        serialized = serializer.serialize_graph(nodes, connections)
        
        assert serialized['version'] == serializer.FORMAT_VERSION
        assert len(serialized['nodes']) == 4
        assert len(serialized['connections']) == 3
        assert serialized['metadata']['node_count'] == 4
        assert serialized['metadata']['connection_count'] == 3
    
    def test_serialize_node_properties(self, serializer, sample_graph):
        """Test that node properties are serialized correctly"""
        nodes, connections = sample_graph
        
        serialized = serializer.serialize_graph(nodes, connections)
        
        # Check first node (IntegerNode with value 5)
        first_node = serialized['nodes'][0]
        assert first_node['type'] == 'IntegerNode'
        assert first_node['properties']['value'] == 5
        assert first_node['x'] == 100
        assert first_node['y'] == 100
    
    def test_serialize_connections(self, serializer, sample_graph):
        """Test that connections are serialized with correct references"""
        nodes, connections = sample_graph
        
        serialized = serializer.serialize_graph(nodes, connections)
        
        # Check first connection
        first_conn = serialized['connections'][0]
        assert first_conn['source_node_idx'] == 0
        assert first_conn['target_node_idx'] == 2
        assert 'source_socket_name' in first_conn
        assert 'target_socket_name' in first_conn
    
    def test_deserialize_graph(self, serializer, sample_graph):
        """Test graph deserialization"""
        nodes, connections = sample_graph
        
        serialized = serializer.serialize_graph(nodes, connections)
        deserialized_nodes, deserialized_connections = serializer.deserialize_graph(serialized)
        
        assert len(deserialized_nodes) == 4
        assert len(deserialized_connections) == 3
        
        # Check node types
        assert deserialized_nodes[0].__class__.__name__ == 'IntegerNode'
        assert deserialized_nodes[1].__class__.__name__ == 'IntegerNode'
        assert deserialized_nodes[2].__class__.__name__ == 'AddNode'
        assert deserialized_nodes[3].__class__.__name__ == 'DisplayNode'
    
    def test_serialize_deserialize_roundtrip(self, serializer, sample_graph):
        """Test that serialization and deserialization preserve graph structure"""
        original_nodes, original_connections = sample_graph
        
        # Serialize
        serialized = serializer.serialize_graph(original_nodes, original_connections)
        
        # Deserialize
        loaded_nodes, loaded_connections = serializer.deserialize_graph(serialized)
        
        # Verify structure is preserved
        assert len(loaded_nodes) == len(original_nodes)
        assert len(loaded_connections) == len(original_connections)
        
        # Verify connection topology
        for i, orig_conn in enumerate(original_connections):
            loaded_conn = loaded_connections[i]
            # Node indices should match
            assert loaded_conn['source_node'] == loaded_nodes[i]  # Approximate check
    
    def test_save_graph_to_file(self, serializer, sample_graph, temp_graphs_dir):
        """Test saving a graph to a file"""
        nodes, connections = sample_graph
        serializer.graphs_directory = temp_graphs_dir
        
        filepath = serializer.save_graph(nodes, connections, 'test_graph')
        
        assert os.path.exists(filepath)
        assert filepath.endswith('test_graph.json')
        
        # Verify file contents
        with open(filepath, 'r') as f:
            data = json.load(f)
            assert data['version'] == serializer.FORMAT_VERSION
            assert len(data['nodes']) == 4
    
    def test_load_graph_from_file(self, serializer, sample_graph, temp_graphs_dir):
        """Test loading a graph from a file"""
        nodes, connections = sample_graph
        serializer.graphs_directory = temp_graphs_dir
        
        # Save first
        serializer.save_graph(nodes, connections, 'test_load')
        
        # Load
        loaded_nodes, loaded_connections = serializer.load_graph('test_load')
        
        assert len(loaded_nodes) == 4
        assert len(loaded_connections) == 3
    
    def test_load_nonexistent_graph(self, serializer, temp_graphs_dir):
        """Test that loading a nonexistent graph raises error"""
        serializer.graphs_directory = temp_graphs_dir
        
        with pytest.raises(FileNotFoundError):
            serializer.load_graph('nonexistent')
    
    def test_list_saved_graphs(self, serializer, sample_graph, temp_graphs_dir):
        """Test listing saved graphs"""
        nodes, connections = sample_graph
        serializer.graphs_directory = temp_graphs_dir
        
        # Save a few graphs
        serializer.save_graph(nodes, connections, 'graph1')
        serializer.save_graph(nodes, connections, 'graph2')
        serializer.save_graph(nodes, connections, 'graph3')
        
        graphs = serializer.list_saved_graphs()
        
        assert 'graph1' in graphs
        assert 'graph2' in graphs
        assert 'graph3' in graphs
        assert len(graphs) == 3
    
    def test_delete_graph(self, serializer, sample_graph, temp_graphs_dir):
        """Test deleting a saved graph"""
        nodes, connections = sample_graph
        serializer.graphs_directory = temp_graphs_dir
        
        # Save a graph
        serializer.save_graph(nodes, connections, 'delete_me')
        assert 'delete_me' in serializer.list_saved_graphs()
        
        # Delete it
        result = serializer.delete_graph('delete_me')
        assert result is True
        assert 'delete_me' not in serializer.list_saved_graphs()
    
    def test_export_import_graph(self, serializer, sample_graph):
        """Test exporting and importing graphs to arbitrary locations"""
        nodes, connections = sample_graph
        
        with tempfile.TemporaryDirectory() as temp_dir:
            filepath = os.path.join(temp_dir, 'exported_graph.json')
            
            # Export
            exported_path = serializer.export_graph(nodes, connections, filepath)
            assert os.path.exists(exported_path)
            
            # Import
            imported_nodes, imported_connections = serializer.import_graph(filepath)
            assert len(imported_nodes) == 4
            assert len(imported_connections) == 3


class TestSubGraphNode:
    """Tests for the SubGraphNode class"""
    
    @pytest.fixture
    def sample_subgraph_nodes(self):
        """Create nodes for a sub-graph"""
        return [
            IntegerNode(50, 50, value=10),
            IntegerNode(150, 50, value=20),
            AddNode(250, 50),
            DisplayNode(350, 50)
        ]
    
    def test_subgraph_node_creation(self):
        """Test creating a SubGraphNode"""
        node = SubGraphNode(100, 100, "TestSubGraph")
        
        assert node.subgraph_name == "TestSubGraph"
        assert node.title == "TestSubGraph"
        assert len(node.subgraph_nodes) == 0
        assert len(node.subgraph_connections) == 0
    
    def test_subgraph_node_with_nodes(self, sample_subgraph_nodes):
        """Test SubGraphNode with internal nodes"""
        node = SubGraphNode(100, 100, "WithNodes",
                          subgraph_nodes=sample_subgraph_nodes)
        
        assert len(node.subgraph_nodes) == 4
        assert node.subgraph_nodes[0].__class__.__name__ == 'IntegerNode'
    
    def test_set_input_interface(self, sample_subgraph_nodes):
        """Test setting input interface nodes"""
        node = SubGraphNode(100, 100, "InputTest",
                          subgraph_nodes=sample_subgraph_nodes)
        
        node.set_input_interface(sample_subgraph_nodes[0])
        
        assert sample_subgraph_nodes[0] in node.input_interface_nodes
    
    def test_set_output_interface(self, sample_subgraph_nodes):
        """Test setting output interface nodes"""
        node = SubGraphNode(100, 100, "OutputTest",
                          subgraph_nodes=sample_subgraph_nodes)
        
        node.set_output_interface(sample_subgraph_nodes[3])
        
        assert sample_subgraph_nodes[3] in node.output_interface_nodes
    
    def test_expose_input(self, sample_subgraph_nodes):
        """Test exposing an input from sub-graph node"""
        # Create a simple arithmetic node that has inputs
        add_node = AddNode(50, 50)
        add_node.title = "InputNode"
        
        node = SubGraphNode(100, 100, "ExposeTest",
                          subgraph_nodes=[add_node])
        
        node.expose_input("InputNode")
        
        # Should have added an input socket
        assert len(node.input_sockets) > 0
        assert "InputNode" in node.input_sockets[0]['name']
    
    def test_expose_output(self, sample_subgraph_nodes):
        """Test exposing an output from sub-graph node"""
        # Create a simple arithmetic node for output
        add_node = AddNode(250, 50)
        add_node.title = "OutputNode"
        
        node = SubGraphNode(100, 100, "ExposeTest",
                          subgraph_nodes=[add_node])
        
        node.expose_output("OutputNode")
        
        # Should have added an output socket
        assert len(node.output_sockets) > 0
        assert "OutputNode" in node.output_sockets[0]['name']
    
    def test_subgraph_node_to_dict(self, sample_subgraph_nodes):
        """Test serializing SubGraphNode to dictionary"""
        connections = []
        node = SubGraphNode(100, 100, "SerializeTest",
                          subgraph_nodes=sample_subgraph_nodes,
                          subgraph_connections=connections)
        
        data = node.to_dict()
        
        assert data['type'] == "SubGraphNode"
        assert data['name'] == "SerializeTest"
        assert 'subgraph' in data
        assert 'nodes' in data['subgraph']
        assert 'connections' in data['subgraph']
    
    def test_subgraph_node_from_dict(self, sample_subgraph_nodes):
        """Test deserializing SubGraphNode from dictionary"""
        connections = []
        original_node = SubGraphNode(100, 100, "DeserializeTest",
                                   subgraph_nodes=sample_subgraph_nodes,
                                   subgraph_connections=connections)
        
        data = original_node.to_dict()
        serializer = GraphSerializer()
        serializer.set_node_registry(get_node_registry())
        
        restored_node = SubGraphNode.from_dict(data, serializer)
        
        assert restored_node.subgraph_name == "DeserializeTest"
        assert len(restored_node.subgraph_nodes) == 4
    
    def test_save_as_template(self, sample_subgraph_nodes):
        """Test saving SubGraphNode as a template"""
        node = SubGraphNode(100, 100, "TemplateTest",
                          subgraph_nodes=sample_subgraph_nodes)
        
        with tempfile.TemporaryDirectory() as temp_dir:
            node.serializer.graphs_directory = temp_dir
            filepath = node.save_as_template("my_template")
            
            assert os.path.exists(filepath)
            assert "my_template" in filepath
    
    def test_load_from_template(self, sample_subgraph_nodes):
        """Test loading SubGraphNode from a template"""
        original_node = SubGraphNode(100, 100, "TemplateLoad",
                                   subgraph_nodes=sample_subgraph_nodes)
        
        with tempfile.TemporaryDirectory() as temp_dir:
            original_node.serializer.graphs_directory = temp_dir
            original_node.serializer.set_node_registry(get_node_registry())
            original_node.save_as_template("load_test")
            
            # Load from template
            loaded_node = SubGraphNode.load_from_template(
                "load_test", 200, 200,
                original_node.serializer
            )
            
            assert loaded_node.subgraph_name == "load_test"
            assert len(loaded_node.subgraph_nodes) == 4
            assert loaded_node.rect.x == 200
            assert loaded_node.rect.y == 200
    
    def test_subgraph_node_compute(self, sample_subgraph_nodes):
        """Test computing a SubGraphNode"""
        connections = [
            {
                'source_node': sample_subgraph_nodes[0],
                'source_socket': sample_subgraph_nodes[0].output_sockets[0],
                'target_node': sample_subgraph_nodes[2],
                'target_socket': sample_subgraph_nodes[2].input_sockets[0]
            },
            {
                'source_node': sample_subgraph_nodes[1],
                'source_socket': sample_subgraph_nodes[1].output_sockets[0],
                'target_node': sample_subgraph_nodes[2],
                'target_socket': sample_subgraph_nodes[2].input_sockets[1]
            }
        ]
        
        # Link sockets in internal graph
        for conn in connections:
            conn['target_socket']['connection'] = conn
        
        node = SubGraphNode(100, 100, "ComputeTest",
                          subgraph_nodes=sample_subgraph_nodes,
                          subgraph_connections=connections)
        
        node.expose_input("IntegerNode", "value")
        node.expose_output("AddNode", "sum")
        node.set_input_interface(sample_subgraph_nodes[0])
        node.set_output_interface(sample_subgraph_nodes[2])
        
        # Should not raise an exception
        node.compute()


class TestGraphIntegration:
    """Integration tests for serialization and sub-graphs"""
    
    def test_full_workflow(self):
        """Test complete workflow: create, serialize, deserialize, execute"""
        serializer = GraphSerializer()
        serializer.set_node_registry(get_node_registry())
        
        # Create a graph
        nodes = [
            IntegerNode(100, 100, value=5),
            IntegerNode(200, 100, value=3),
            AddNode(300, 100)
        ]
        
        connections = [
            {
                'source_node': nodes[0],
                'source_socket': nodes[0].output_sockets[0],
                'target_node': nodes[2],
                'target_socket': nodes[2].input_sockets[0]
            },
            {
                'source_node': nodes[1],
                'source_socket': nodes[1].output_sockets[0],
                'target_node': nodes[2],
                'target_socket': nodes[2].input_sockets[1]
            }
        ]
        
        with tempfile.TemporaryDirectory() as temp_dir:
            serializer.graphs_directory = temp_dir
            
            # Save
            serializer.save_graph(nodes, connections, 'workflow_test')
            
            # Load
            loaded_nodes, loaded_connections = serializer.load_graph('workflow_test')
            
            # Verify
            assert len(loaded_nodes) == 3
            assert len(loaded_connections) == 2
            
            # Verify we can use loaded nodes
            assert loaded_nodes[0].__class__.__name__ == 'IntegerNode'
            assert loaded_nodes[2].__class__.__name__ == 'AddNode'
    
    def test_nested_subgraph(self):
        """Test creating a SubGraph that contains another SubGraph"""
        serializer = GraphSerializer()
        serializer.set_node_registry(get_node_registry())
        
        # Create inner sub-graph
        inner_nodes = [
            IntegerNode(50, 50, value=2),
            AddNode(150, 50)
        ]
        
        inner_connections = [
            {
                'source_node': inner_nodes[0],
                'source_socket': inner_nodes[0].output_sockets[0],
                'target_node': inner_nodes[1],
                'target_socket': inner_nodes[1].input_sockets[0]
            }
        ]
        
        inner_subgraph = SubGraphNode(
            100, 100, "InnerSubGraph",
            subgraph_nodes=inner_nodes,
            subgraph_connections=inner_connections
        )
        
        # Create outer sub-graph containing the inner one
        outer_nodes = [
            IntegerNode(50, 50, value=5),
            inner_subgraph
        ]
        
        outer_connections = []
        
        outer_subgraph = SubGraphNode(
            100, 100, "OuterSubGraph",
            subgraph_nodes=outer_nodes,
            subgraph_connections=outer_connections
        )
        
        # Should be able to serialize without error
        serialized = serializer.serialize_graph(outer_nodes, outer_connections)
        assert len(serialized['nodes']) == 2
        assert serialized['nodes'][1]['type'] == 'SubGraphNode'
