"""
Tests for Scientific & Data Analysis nodes (Category 3)
Tests linear regression, polynomial fitting, clustering, PCA, FFT, and interpolation nodes
"""
import pytest
import math
from nodes.statistical_nodes import (
    LinearRegressionNode, PolynomialFitNode, KMeansNode, PCANode,
    FFTNode, LinearInterpolationNode, SplineInterpolationNode,
    NearestNeighborInterpolationNode
)
from type_system import TypedValue, ArrayType, IntType, FloatType, ErrorType


def set_test_input(node, input_index, value):
    """Mock a connected input for testing"""
    if not isinstance(value, TypedValue):
        if isinstance(value, (list, tuple)):
            value = TypedValue(value, ArrayType())
        elif isinstance(value, float):
            value = TypedValue(value, FloatType())
        else:
            value = TypedValue(value, IntType())
    
    class MockNode:
        def __init__(self, val):
            self.values = {"value": val}
            self.id = id(self)
    
    mock_source = MockNode(value)
    node.input_sockets[input_index]['connection'] = {
        'source_node': mock_source,
        'source_socket': {'name': 'value'}
    }


class TestLinearRegression:
    """Test linear regression node"""
    
    def test_simple_linear_data(self):
        """Test with perfect linear relationship y = 2x + 1"""
        node = LinearRegressionNode(0, 0)
        x_vals = [0, 1, 2, 3, 4]
        y_vals = [1, 3, 5, 7, 9]
        
        set_test_input(node, 0, x_vals)
        set_test_input(node, 1, y_vals)
        
        node.compute()
        
        slope = node.values["slope"].value
        intercept = node.values["intercept"].value
        r_squared = node.values["r_squared"].value
        
        assert abs(slope - 2.0) < 0.01
        assert abs(intercept - 1.0) < 0.01
        assert r_squared > 0.99
    
    def test_noisy_linear_data(self):
        """Test with noisy data"""
        node = LinearRegressionNode(0, 0)
        x_vals = [1, 2, 3, 4, 5]
        y_vals = [2.1, 3.9, 6.2, 7.8, 10.1]
        
        set_test_input(node, 0, x_vals)
        set_test_input(node, 1, y_vals)
        
        node.compute()
        
        slope = node.values["slope"].value
        intercept = node.values["intercept"].value
        r_squared = node.values["r_squared"].value
        
        # Should still be approximately linear
        assert 1.5 < slope < 2.5
        assert -1 < intercept < 2
        assert r_squared > 0.95
    
    def test_mismatched_array_lengths(self):
        """Test error handling for mismatched array lengths"""
        node = LinearRegressionNode(0, 0)
        x_vals = [1, 2, 3]
        y_vals = [1, 2]
        
        set_test_input(node, 0, x_vals)
        set_test_input(node, 1, y_vals)
        
        node.compute()
        
        assert node.values["slope"].is_error()
    
    def test_empty_array(self):
        """Test error handling for empty arrays"""
        node = LinearRegressionNode(0, 0)
        set_test_input(node, 0, [])
        set_test_input(node, 1, [])
        
        node.compute()
        
        assert node.values["slope"].is_error()


class TestPolynomialFit:
    """Test polynomial fitting node"""
    
    def test_quadratic_fit(self):
        """Test fitting a quadratic polynomial"""
        node = PolynomialFitNode(0, 0)
        x_vals = [0, 1, 2, 3, 4]
        y_vals = [0, 1, 4, 9, 16]  # y = x^2
        
        set_test_input(node, 0, x_vals)
        set_test_input(node, 1, y_vals)
        set_test_input(node, 2, 2)  # degree = 2
        
        node.compute()
        
        coeffs = node.values["coefficients"].value
        r_squared = node.values["r_squared"].value
        
        # Should have 3 coefficients for degree 2
        assert len(coeffs) == 3
        # R-squared should be very close to 1
        assert r_squared > 0.99
    
    def test_linear_fit(self):
        """Test fitting a linear polynomial (degree 1)"""
        node = PolynomialFitNode(0, 0)
        x_vals = [1, 2, 3, 4]
        y_vals = [2, 4, 6, 8]
        
        set_test_input(node, 0, x_vals)
        set_test_input(node, 1, y_vals)
        set_test_input(node, 2, 1)  # degree = 1
        
        node.compute()
        
        coeffs = node.values["coefficients"].value
        
        # Should have 2 coefficients
        assert len(coeffs) == 2
    
    def test_invalid_degree(self):
        """Test error handling for invalid degree"""
        node = PolynomialFitNode(0, 0)
        x_vals = [1, 2, 3]
        y_vals = [1, 2, 3]
        
        set_test_input(node, 0, x_vals)
        set_test_input(node, 1, y_vals)
        set_test_input(node, 2, 10)  # degree > len(data) - 1
        
        node.compute()
        
        assert node.values["coefficients"].is_error()


class TestKMeans:
    """Test K-means clustering node"""
    
    def test_simple_clustering(self):
        """Test clustering with clear clusters"""
        node = KMeansNode(0, 0)
        data = [1, 1.5, 2, 10, 10.5, 11]
        
        set_test_input(node, 0, data)
        set_test_input(node, 1, 2)  # k = 2
        set_test_input(node, 2, 100)  # max_iter
        
        node.compute()
        
        labels = node.values["labels"].value
        centroids = node.values["centroids"].value
        
        # Should have correct number of labels
        assert len(labels) == 6
        # Should have k centroids
        assert len(centroids) == 2
        # Centroids should be roughly at 1.5 and 10.5
        assert min(centroids) < 5 and max(centroids) > 5
    
    def test_single_cluster(self):
        """Test with k=1"""
        node = KMeansNode(0, 0)
        data = [1, 2, 3, 4, 5]
        
        set_test_input(node, 0, data)
        set_test_input(node, 1, 1)  # k = 1
        
        node.compute()
        
        labels = node.values["labels"].value
        centroids = node.values["centroids"].value
        
        # All should be in same cluster
        assert all(l == 0 for l in labels)
        assert len(centroids) == 1
    
    def test_invalid_k(self):
        """Test error handling for invalid k"""
        node = KMeansNode(0, 0)
        data = [1, 2, 3]
        
        set_test_input(node, 0, data)
        set_test_input(node, 1, 10)  # k > len(data)
        
        node.compute()
        
        assert node.values["labels"].is_error()


class TestPCA:
    """Test Principal Component Analysis node"""
    
    def test_pca_2d_reduction(self):
        """Test PCA reducing 2D data to 1D"""
        node = PCANode(0, 0)
        # Correlated 2D data
        data = [[1, 1], [2, 2], [3, 3], [4, 4]]
        
        set_test_input(node, 0, data)
        set_test_input(node, 1, 1)  # n_components = 1
        
        node.compute()
        
        transformed = node.values["transformed"].value
        explained_var = node.values["explained_variance"].value
        components = node.values["components"].value
        
        # Transformed should be 1D
        assert len(transformed) == 4
        assert len(transformed[0]) == 1
        
        # Should have 1 component
        assert len(components) == 1
        assert len(explained_var) == 1
    
    def test_pca_two_components(self):
        """Test PCA with 2 components"""
        node = PCANode(0, 0)
        data = [[1, 2, 3], [2, 3, 4], [3, 4, 5], [4, 5, 6]]
        
        set_test_input(node, 0, data)
        set_test_input(node, 1, 2)  # n_components = 2
        
        node.compute()
        
        transformed = node.values["transformed"].value
        
        # Should have 4 samples with 2 components each
        assert len(transformed) == 4
        assert len(transformed[0]) == 2
    
    def test_invalid_n_components(self):
        """Test error handling for invalid n_components"""
        node = PCANode(0, 0)
        data = [[1, 2], [2, 3]]
        
        set_test_input(node, 0, data)
        set_test_input(node, 1, 10)  # n_components > n_features
        
        node.compute()
        
        assert node.values["transformed"].is_error()


class TestFFT:
    """Test Fast Fourier Transform node"""
    
    def test_constant_signal(self):
        """Test FFT of constant signal"""
        node = FFTNode(0, 0)
        signal = [5.0] * 8
        
        set_test_input(node, 0, signal)
        node.compute()
        
        magnitudes = node.values["magnitudes"].value
        frequencies = node.values["frequencies"].value
        
        assert len(magnitudes) == 8
        assert len(frequencies) == 8
        # First magnitude should be largest (DC component)
        assert magnitudes[0] > max(magnitudes[1:])
    
    def test_sine_wave(self):
        """Test FFT of sine wave"""
        node = FFTNode(0, 0)
        # Generate sine wave at frequency 1
        signal = [math.sin(2 * math.pi * i / 8) for i in range(8)]
        
        set_test_input(node, 0, signal)
        node.compute()
        
        magnitudes = node.values["magnitudes"].value
        frequencies = node.values["frequencies"].value
        
        assert len(magnitudes) == 8
        assert len(frequencies) == 8
    
    def test_empty_signal(self):
        """Test error handling for empty signal"""
        node = FFTNode(0, 0)
        set_test_input(node, 0, [])
        
        node.compute()
        
        assert node.values["magnitudes"].is_error()


class TestLinearInterpolation:
    """Test linear interpolation node"""
    
    def test_basic_interpolation(self):
        """Test basic linear interpolation"""
        node = LinearInterpolationNode(0, 0)
        x_points = [0, 1, 2, 3]
        y_points = [0, 2, 4, 6]
        
        set_test_input(node, 0, x_points)
        set_test_input(node, 1, y_points)
        set_test_input(node, 2, 1.5)  # x_eval = 1.5
        
        node.compute()
        
        y_eval = node.values["y_eval"].value
        
        # Should interpolate to 3.0
        assert abs(y_eval - 3.0) < 0.01
    
    def test_boundary_values(self):
        """Test interpolation at boundaries"""
        node = LinearInterpolationNode(0, 0)
        x_points = [1, 2, 3]
        y_points = [10, 20, 30]
        
        set_test_input(node, 0, x_points)
        set_test_input(node, 1, y_points)
        set_test_input(node, 2, 1.0)  # At boundary
        
        node.compute()
        
        y_eval = node.values["y_eval"].value
        
        assert abs(y_eval - 10.0) < 0.01
    
    def test_extrapolation_beyond_right(self):
        """Test extrapolation beyond right boundary"""
        node = LinearInterpolationNode(0, 0)
        x_points = [0, 1, 2]
        y_points = [0, 1, 2]
        
        set_test_input(node, 0, x_points)
        set_test_input(node, 1, y_points)
        set_test_input(node, 2, 10.0)  # Beyond right boundary
        
        node.compute()
        
        y_eval = node.values["y_eval"].value
        
        # Should return last y value
        assert abs(y_eval - 2.0) < 0.01
    
    def test_mismatched_points(self):
        """Test error for mismatched arrays"""
        node = LinearInterpolationNode(0, 0)
        set_test_input(node, 0, [1, 2, 3])
        set_test_input(node, 1, [1, 2])  # Mismatch
        set_test_input(node, 2, 2.0)
        
        node.compute()
        
        assert node.values["y_eval"].is_error()


class TestSplineInterpolation:
    """Test cubic spline interpolation node"""
    
    def test_basic_spline(self):
        """Test basic spline interpolation"""
        node = SplineInterpolationNode(0, 0)
        x_points = [0, 1, 2, 3]
        y_points = [0, 1, 0, 1]
        
        set_test_input(node, 0, x_points)
        set_test_input(node, 1, y_points)
        set_test_input(node, 2, 1.5)
        
        node.compute()
        
        # Should not error
        assert not node.values["y_eval"].is_error()
    
    def test_spline_boundary(self):
        """Test spline at boundary"""
        node = SplineInterpolationNode(0, 0)
        x_points = [0, 1, 2]
        y_points = [5, 10, 15]
        
        set_test_input(node, 0, x_points)
        set_test_input(node, 1, y_points)
        set_test_input(node, 2, 0.0)
        
        node.compute()
        
        y_eval = node.values["y_eval"].value
        
        # Should return first y value
        assert abs(y_eval - 5.0) < 0.01


class TestNearestNeighborInterpolation:
    """Test nearest neighbor interpolation node"""
    
    def test_nearest_neighbor_exact(self):
        """Test when x matches exactly"""
        node = NearestNeighborInterpolationNode(0, 0)
        x_points = [1, 2, 3, 4]
        y_points = [10, 20, 30, 40]
        
        set_test_input(node, 0, x_points)
        set_test_input(node, 1, y_points)
        set_test_input(node, 2, 2.0)
        
        node.compute()
        
        y_eval = node.values["y_eval"].value
        
        assert abs(y_eval - 20.0) < 0.01
    
    def test_nearest_neighbor_between(self):
        """Test when x is between points"""
        node = NearestNeighborInterpolationNode(0, 0)
        x_points = [0, 10, 20]
        y_points = [5, 15, 25]
        
        set_test_input(node, 0, x_points)
        set_test_input(node, 1, y_points)
        set_test_input(node, 2, 7.0)  # Closer to 10 than 0
        
        node.compute()
        
        y_eval = node.values["y_eval"].value
        
        # Should return value of nearest point (which is at x=10, y=15)
        assert abs(y_eval - 15.0) < 0.01
    
    def test_nearest_neighbor_single_point(self):
        """Test with single point"""
        node = NearestNeighborInterpolationNode(0, 0)
        x_points = [5.0]
        y_points = [50.0]
        
        set_test_input(node, 0, x_points)
        set_test_input(node, 1, y_points)
        set_test_input(node, 2, 100.0)
        
        node.compute()
        
        y_eval = node.values["y_eval"].value
        
        # Should return the only value
        assert abs(y_eval - 50.0) < 0.01


class TestCodeGeneration:
    """Test code generation for scientific nodes"""
    
    def test_linear_regression_codegen(self):
        """Test linear regression code generation"""
        node = LinearRegressionNode(0, 0)
        variable_map = {}
        
        code = node.generate_code(0, variable_map)
        
        # Code should contain regression calculations
        assert "sum_x" in code
        assert "slope" in code
        assert "r_squared" in code
    
    def test_fft_codegen(self):
        """Test FFT code generation"""
        node = FFTNode(0, 0)
        variable_map = {}
        
        code = node.generate_code(0, variable_map)
        
        # Code should reference numpy FFT
        assert "fft" in code or "FFT" in code


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
