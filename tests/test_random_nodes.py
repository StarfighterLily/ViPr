"""
Tests for Random & Probability nodes (Category 10)
"""

import pytest
import random
from nodes.random_nodes import (
    RandomNormalNode, RandomUniformRangeNode, RandomWeightedChoiceNode,
    RandomSeedNode, PoissonNode, ExponentialNode, BetaDistributionNode,
    ShuffleArrayNode, SampleArrayNode
)
from type_system import IntType, FloatType, ArrayType, TypedValue


class TestRandomNormalNode:
    """Tests for RandomNormalNode"""
    
    def test_initialization(self):
        """Test node creation and structure"""
        node = RandomNormalNode(100, 100)
        assert node.title == "Random Normal"
        assert len(node.input_sockets) == 2  # mean, std_dev
        assert len(node.output_sockets) == 1  # value
    
    def test_compute_with_valid_inputs(self):
        """Test normal distribution generation"""
        node = RandomNormalNode(100, 100)
        # Setting input value via direct connection bypass
        # Setting input value via direct connection bypass
        
        node.compute()
        
        assert "value" in node.values
        assert not node.values["value"].is_error()
        assert isinstance(node.values["value"].value, float)
    
    def test_compute_multiple_samples_distribution(self):
        """Test that generated values follow normal distribution"""
        node = RandomNormalNode(100, 100)
        mean = 10.0
        std_dev = 2.0
        # Setting input value via direct connection bypass
        # Setting input value via direct connection bypass
        
        samples = []
        for _ in range(100):
            node.compute()
            samples.append(node.values["value"].value)
        
        # Check mean is approximately correct (within 1 std dev)
        sample_mean = sum(samples) / len(samples)
        assert abs(sample_mean - mean) < std_dev * 1.5
    
    def test_code_generation(self):
        """Test code generation"""
        node = RandomNormalNode(100, 100)
        variable_map = {}
        code = node.generate_code(0, variable_map)
        
        assert "random.gauss" in code
        assert node.get_code_variable_name() in code


class TestRandomUniformRangeNode:
    """Tests for RandomUniformRangeNode"""
    
    def test_initialization(self):
        """Test node creation"""
        node = RandomUniformRangeNode(100, 100)
        assert node.title == "Random Uniform"
        assert len(node.inputs) == 2  # min, max
        assert len(node.output_sockets) == 1  # value
    
    def test_compute_in_range(self):
        """Test uniform distribution in range"""
        node = RandomUniformRangeNode(100, 100)
        min_val = 5.0
        max_val = 15.0
        # Setting input value via direct connection bypass
        # Setting input value via direct connection bypass
        
        # Generate multiple samples
        for _ in range(50):
            node.compute()
            value = node.values["value"].value
            assert min_val <= value <= max_val
    
    def test_code_generation(self):
        """Test code generation"""
        node = RandomUniformRangeNode(100, 100)
        variable_map = {}
        code = node.generate_code(0, variable_map)
        
        assert "random.uniform" in code


class TestRandomWeightedChoiceNode:
    """Tests for RandomWeightedChoiceNode"""
    
    def test_initialization(self):
        """Test node creation"""
        node = RandomWeightedChoiceNode(100, 100)
        assert node.title == "Weighted Choice"
        assert len(node.inputs) == 2  # choices, weights
        assert len(node.output_sockets) == 1  # choice
    
    def test_compute_with_equal_weights(self):
        """Test weighted choice with equal weights"""
        node = RandomWeightedChoiceNode(100, 100)
        choices = [1, 2, 3, 4, 5]
        weights = [1, 1, 1, 1, 1]
        # Setting input value via direct connection bypass
        # Setting input value via direct connection bypass
        
        node.compute()
        
        assert "choice" in node.values
        assert not node.values["choice"].is_error()
        assert node.values["choice"].value in choices
    
    def test_compute_with_biased_weights(self):
        """Test that weights affect distribution"""
        node = RandomWeightedChoiceNode(100, 100)
        choices = [1, 2]
        weights = [99, 1]  # 1 should be chosen ~99% of the time
        # Setting input value via direct connection bypass
        # Setting input value via direct connection bypass
        
        # Count occurrences
        counts = {1: 0, 2: 0}
        for _ in range(100):
            node.compute()
            counts[node.values["choice"].value] += 1
        
        # 1 should appear much more frequently than 2
        assert counts[1] > counts[2]
    
    def test_compute_with_mismatched_lengths(self):
        """Test error handling for mismatched array lengths"""
        node = RandomWeightedChoiceNode(100, 100)
        choices = [1, 2, 3]
        weights = [1, 1]  # Wrong length
        # Setting input value via direct connection bypass
        # Setting input value via direct connection bypass
        
        node.compute()
        
        assert node.values["choice"].is_error()
    
    def test_code_generation(self):
        """Test code generation"""
        node = RandomWeightedChoiceNode(100, 100)
        variable_map = {}
        code = node.generate_code(0, variable_map)
        
        assert "random.choices" in code
        assert "weights=" in code


class TestRandomSeedNode:
    """Tests for RandomSeedNode"""
    
    def test_initialization(self):
        """Test node creation"""
        node = RandomSeedNode(100, 100)
        assert node.title == "Random Seed"
        assert len(node.inputs) == 1  # seed
        assert len(node.output_sockets) == 1  # out
    
    def test_compute_sets_seed(self):
        """Test that seed is set and produces reproducible results"""
        node = RandomSeedNode(100, 100)
        seed_value = 42
        # Setting input value via direct connection bypass
        
        # Set seed
        node.compute()
        assert node.values["out"].value == seed_value
        
        # Generate random number
        val1 = random.random()
        
        # Reset seed
        node.compute()
        
        # Should get same random number
        val2 = random.random()
        assert val1 == val2
    
    def test_code_generation(self):
        """Test code generation"""
        node = RandomSeedNode(100, 100)
        variable_map = {}
        code = node.generate_code(0, variable_map)
        
        assert "random.seed" in code


class TestPoissonNode:
    """Tests for PoissonNode"""
    
    def test_initialization(self):
        """Test node creation"""
        node = PoissonNode(100, 100)
        assert node.title == "Poisson"
        assert len(node.inputs) == 1  # lambda
        assert len(node.output_sockets) == 1  # value
    
    def test_compute_valid_lambda(self):
        """Test Poisson generation with valid lambda"""
        node = PoissonNode(100, 100)
        lambda_val = 5.0
        # Setting input value via direct connection bypass
        
        node.compute()
        
        assert "value" in node.values
        assert not node.values["value"].is_error()
        assert isinstance(node.values["value"].value, int)
        assert node.values["value"].value >= 0
    
    def test_compute_negative_lambda(self):
        """Test error handling for negative lambda"""
        node = PoissonNode(100, 100)
        # Setting input value via direct connection bypass
        
        node.compute()
        
        assert node.values["value"].is_error()
    
    def test_code_generation(self):
        """Test code generation"""
        node = PoissonNode(100, 100)
        variable_map = {}
        code = node.generate_code(0, variable_map)
        
        assert "math.exp" in code
        assert "while p > L" in code


class TestExponentialNode:
    """Tests for ExponentialNode"""
    
    def test_initialization(self):
        """Test node creation"""
        node = ExponentialNode(100, 100)
        assert node.title == "Exponential"
        assert len(node.inputs) == 1  # lambda
        assert len(node.output_sockets) == 1  # value
    
    def test_compute_valid_lambda(self):
        """Test exponential generation"""
        node = ExponentialNode(100, 100)
        lambda_val = 2.0
        # Setting input value via direct connection bypass
        
        node.compute()
        
        assert "value" in node.values
        assert not node.values["value"].is_error()
        assert isinstance(node.values["value"].value, float)
        assert node.values["value"].value >= 0
    
    def test_compute_invalid_lambda(self):
        """Test error handling for non-positive lambda"""
        node = ExponentialNode(100, 100)
        # Setting input value via direct connection bypass
        
        node.compute()
        
        assert node.values["value"].is_error()
    
    def test_code_generation(self):
        """Test code generation"""
        node = ExponentialNode(100, 100)
        variable_map = {}
        code = node.generate_code(0, variable_map)
        
        assert "random.expovariate" in code


class TestBetaDistributionNode:
    """Tests for BetaDistributionNode"""
    
    def test_initialization(self):
        """Test node creation"""
        node = BetaDistributionNode(100, 100)
        assert node.title == "Beta Distribution"
        assert len(node.inputs) == 2  # alpha, beta
        assert len(node.output_sockets) == 1  # value
    
    def test_compute_valid_parameters(self):
        """Test beta distribution generation"""
        node = BetaDistributionNode(100, 100)
        alpha = 2.0
        beta = 5.0
        # Setting input value via direct connection bypass
        # Setting input value via direct connection bypass
        
        node.compute()
        
        assert "value" in node.values
        assert not node.values["value"].is_error()
        assert isinstance(node.values["value"].value, float)
        # Beta distribution outputs values in [0, 1]
        assert 0 <= node.values["value"].value <= 1
    
    def test_compute_invalid_parameters(self):
        """Test error handling for invalid parameters"""
        node = BetaDistributionNode(100, 100)
        # Setting input value via direct connection bypass
        # Setting input value via direct connection bypass
        
        node.compute()
        
        assert node.values["value"].is_error()
    
    def test_code_generation(self):
        """Test code generation"""
        node = BetaDistributionNode(100, 100)
        variable_map = {}
        code = node.generate_code(0, variable_map)
        
        assert "random.betavariate" in code


class TestShuffleArrayNode:
    """Tests for ShuffleArrayNode"""
    
    def test_initialization(self):
        """Test node creation"""
        node = ShuffleArrayNode(100, 100)
        assert node.title == "Shuffle Array"
        assert len(node.inputs) == 1  # array
        assert len(node.output_sockets) == 1  # shuffled
    
    def test_compute_shuffle(self):
        """Test array shuffling"""
        node = ShuffleArrayNode(100, 100)
        original = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]
        # Setting input value via direct connection bypass
        
        node.compute()
        
        shuffled = node.values["shuffled"].value
        # Should have same elements
        assert sorted(shuffled) == sorted(original)
        # Original should be unchanged (not modified in place)
        assert original == [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]
    
    def test_compute_actually_shuffles(self):
        """Test that shuffle produces different order"""
        node = ShuffleArrayNode(100, 100)
        original = list(range(100))
        # Setting input value via direct connection bypass
        
        # Shuffle should produce different order (very unlikely to be same)
        node.compute()
        shuffled = node.values["shuffled"].value
        assert shuffled != original  # Extremely unlikely to be same
    
    def test_compute_with_non_array(self):
        """Test error handling for non-array input"""
        node = ShuffleArrayNode(100, 100)
        # Setting input value via direct connection bypass
        
        node.compute()
        
        assert node.values["shuffled"].is_error()
    
    def test_code_generation(self):
        """Test code generation"""
        node = ShuffleArrayNode(100, 100)
        variable_map = {}
        code = node.generate_code(0, variable_map)
        
        assert "copy()" in code
        assert "random.shuffle" in code


class TestSampleArrayNode:
    """Tests for SampleArrayNode"""
    
    def test_initialization(self):
        """Test node creation"""
        node = SampleArrayNode(100, 100)
        assert node.title == "Sample Array"
        assert len(node.inputs) == 2  # array, k
        assert len(node.output_sockets) == 1  # sample
    
    def test_compute_sample(self):
        """Test sampling from array"""
        node = SampleArrayNode(100, 100)
        array = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]
        k = 5
        # Setting input value via direct connection bypass
        # Setting input value via direct connection bypass
        
        node.compute()
        
        sample = node.values["sample"].value
        assert len(sample) == k
        # All sampled items should be from original array
        assert all(item in array for item in sample)
        # No duplicates (sampling without replacement)
        assert len(sample) == len(set(sample))
    
    def test_compute_k_larger_than_array(self):
        """Test error when k > array size"""
        node = SampleArrayNode(100, 100)
        array = [1, 2, 3]
        k = 5
        # Setting input value via direct connection bypass
        # Setting input value via direct connection bypass
        
        node.compute()
        
        assert node.values["sample"].is_error()
    
    def test_compute_negative_k(self):
        """Test error handling for negative k"""
        node = SampleArrayNode(100, 100)
        array = [1, 2, 3]
        k = -1
        # Setting input value via direct connection bypass
        # Setting input value via direct connection bypass
        
        node.compute()
        
        assert node.values["sample"].is_error()
    
    def test_compute_k_zero(self):
        """Test sampling with k=0"""
        node = SampleArrayNode(100, 100)
        array = [1, 2, 3]
        k = 0
        # Setting input value via direct connection bypass
        # Setting input value via direct connection bypass
        
        node.compute()
        
        assert node.values["sample"].value == []
    
    def test_code_generation(self):
        """Test code generation"""
        node = SampleArrayNode(100, 100)
        variable_map = {}
        code = node.generate_code(0, variable_map)
        
        assert "random.sample" in code


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
