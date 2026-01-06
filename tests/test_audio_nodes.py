"""
Tests for Audio Processing nodes (Category 12).
"""

import pytest
import math
from nodes.audio_nodes import (
    LoadWavNode, SaveWavNode, GenerateSineWaveNode, GenerateSquareWaveNode,
    GenerateSawtoothWaveNode, AudioVolumeNode, NormalizeAudioNode,
    MixAudioNode, AudioSliceNode, GetAudioInfoNode, SimpleEchoNode,
    SCIPY_AVAILABLE
)
from type_system import TypedValue, IntType, FloatType, StringType, ArrayType, AnyType, ErrorType


def set_test_input(node, input_index, value, value_type=None):
    """Helper to mock a connected input for testing."""
    if not isinstance(value, TypedValue):
        if value_type is None:
            # Infer type
            if isinstance(value, int):
                value_type = IntType()
            elif isinstance(value, float):
                value_type = FloatType()
            elif isinstance(value, str):
                value_type = StringType()
            elif isinstance(value, list):
                value_type = ArrayType()
            else:
                value_type = AnyType()
        value = TypedValue(value, value_type)
    
    class MockNode:
        def __init__(self, val):
            self.values = {"value": val}
    
    mock_source = MockNode(value)
    node.input_sockets[input_index]['connection'] = {
        'source_node': mock_source,
        'source_socket': {'name': 'value'}
    }


class TestAudioSynthesis:
    """Test audio waveform generation nodes."""
    
    def test_generate_sine_wave(self):
        """Test sine wave generation."""
        node = GenerateSineWaveNode(0, 0)
        set_test_input(node, 0, 440.0)  # frequency
        set_test_input(node, 1, 0.1)    # duration
        set_test_input(node, 2, 44100)  # sample_rate
        set_test_input(node, 3, 0.5)    # amplitude
        
        node.compute()
        
        result = node.values["audio"]
        assert not result.is_error()
        
        audio_data = result.value
        assert isinstance(audio_data, dict)
        assert 'samples' in audio_data
        assert 'sample_rate' in audio_data
        assert 'channels' in audio_data
        assert audio_data['sample_rate'] == 44100
        assert audio_data['channels'] == 1
        
        samples = audio_data['samples']
        assert len(samples) == int(44100 * 0.1)
        
        # Check that sine wave properties hold
        assert all(-0.51 <= s <= 0.51 for s in samples)
    
    def test_generate_square_wave(self):
        """Test square wave generation."""
        node = GenerateSquareWaveNode(0, 0)
        set_test_input(node, 0, 440.0)
        set_test_input(node, 1, 0.1)
        set_test_input(node, 2, 44100)
        set_test_input(node, 3, 0.8)
        
        node.compute()
        
        result = node.values["audio"]
        assert not result.is_error()
        
        samples = result.value['samples']
        # Square wave should have only two values: +amplitude and -amplitude
        unique_values = set(samples)
        assert len(unique_values) == 2
        assert 0.8 in unique_values
        assert -0.8 in unique_values
    
    def test_generate_sawtooth_wave(self):
        """Test sawtooth wave generation."""
        node = GenerateSawtoothWaveNode(0, 0)
        set_test_input(node, 0, 100.0)
        set_test_input(node, 1, 0.05)
        set_test_input(node, 2, 44100)
        set_test_input(node, 3, 1.0)
        
        node.compute()
        
        result = node.values["audio"]
        assert not result.is_error()
        
        samples = result.value['samples']
        # Sawtooth should range from -amplitude to +amplitude
        assert min(samples) >= -1.0
        assert max(samples) <= 1.0


class TestAudioEffects:
    """Test audio effect processing nodes."""
    
    def create_test_audio(self, duration=1.0, sample_rate=44100):
        """Create simple test audio data."""
        n_samples = int(sample_rate * duration)
        samples = [0.5 * math.sin(2 * math.pi * 440 * i / sample_rate) for i in range(n_samples)]
        return {
            'samples': samples,
            'sample_rate': sample_rate,
            'channels': 1
        }
    
    def test_audio_volume_increase(self):
        """Test volume increase."""
        node = AudioVolumeNode(0, 0)
        audio = self.create_test_audio(duration=0.1)
        set_test_input(node, 0, audio, AnyType())
        set_test_input(node, 1, 2.0)  # Double volume
        
        node.compute()
        
        result = node.values["audio"]
        assert not result.is_error()
        
        output = result.value
        # Check that samples are amplified but clamped
        assert all(-1.0 <= s <= 1.0 for s in output['samples'])
    
    def test_audio_volume_decrease(self):
        """Test volume decrease."""
        node = AudioVolumeNode(0, 0)
        audio = self.create_test_audio(duration=0.1)
        set_test_input(node, 0, audio, AnyType())
        set_test_input(node, 1, 0.5)  # Half volume
        
        node.compute()
        
        result = node.values["audio"]
        output = result.value
        
        # Reduced volume should have lower amplitude
        original_max = max(abs(s) for s in audio['samples'])
        output_max = max(abs(s) for s in output['samples'])
        assert output_max < original_max
    
    def test_normalize_audio(self):
        """Test audio normalization."""
        node = NormalizeAudioNode(0, 0)
        
        # Create audio with low amplitude
        audio = self.create_test_audio(duration=0.1)
        audio['samples'] = [s * 0.1 for s in audio['samples']]
        
        set_test_input(node, 0, audio, AnyType())
        set_test_input(node, 1, 1.0)  # Target peak
        
        node.compute()
        
        result = node.values["audio"]
        output = result.value
        
        # Peak should be close to target
        peak = max(abs(s) for s in output['samples'])
        assert 0.95 <= peak <= 1.0
    
    def test_echo_effect(self):
        """Test echo/delay effect."""
        node = SimpleEchoNode(0, 0)
        audio = self.create_test_audio(duration=0.5)
        
        set_test_input(node, 0, audio, AnyType())
        set_test_input(node, 1, 0.2)   # 200ms delay
        set_test_input(node, 2, 0.5)   # 50% decay
        
        node.compute()
        
        result = node.values["audio"]
        assert not result.is_error()
        
        output = result.value
        assert len(output['samples']) == len(audio['samples'])
    
    def test_mix_audio(self):
        """Test mixing two audio tracks."""
        node = MixAudioNode(0, 0)
        
        audio1 = self.create_test_audio(duration=0.1)
        audio2 = self.create_test_audio(duration=0.1)
        
        set_test_input(node, 0, audio1, AnyType())
        set_test_input(node, 1, audio2, AnyType())
        set_test_input(node, 2, 0.5)  # Equal mix
        
        node.compute()
        
        result = node.values["audio"]
        assert not result.is_error()
        
        output = result.value
        assert len(output['samples']) == min(len(audio1['samples']), len(audio2['samples']))
        assert all(-1.0 <= s <= 1.0 for s in output['samples'])


class TestAudioUtilities:
    """Test audio utility nodes."""
    
    def create_test_audio(self, duration=1.0, sample_rate=44100):
        """Create simple test audio data."""
        n_samples = int(sample_rate * duration)
        samples = [0.5 * math.sin(2 * math.pi * 440 * i / sample_rate) for i in range(n_samples)]
        return {
            'samples': samples,
            'sample_rate': sample_rate,
            'channels': 1
        }
    
    def test_audio_slice(self):
        """Test audio slicing by time."""
        node = AudioSliceNode(0, 0)
        audio = self.create_test_audio(duration=1.0, sample_rate=44100)
        
        set_test_input(node, 0, audio, AnyType())
        set_test_input(node, 1, 0.2)  # Start at 0.2s
        set_test_input(node, 2, 0.5)  # End at 0.5s
        
        node.compute()
        
        result = node.values["audio"]
        assert not result.is_error()
        
        output = result.value
        expected_samples = int(44100 * 0.3)  # 0.3 seconds
        assert len(output['samples']) == expected_samples
    
    def test_audio_info(self):
        """Test audio metadata extraction."""
        node = GetAudioInfoNode(0, 0)
        audio = self.create_test_audio(duration=2.5, sample_rate=48000)
        
        set_test_input(node, 0, audio, AnyType())
        
        node.compute()
        
        duration = node.values["duration"]
        sample_rate = node.values["sample_rate"]
        channels = node.values["channels"]
        num_samples = node.values["num_samples"]
        
        assert not duration.is_error()
        assert duration.value == 2.5
        assert sample_rate.value == 48000
        assert channels.value == 1
        assert num_samples.value == int(48000 * 2.5)


class TestFrequencyAnalysis:
    """Test frequency analysis nodes."""
    
    @pytest.mark.skipif(not SCIPY_AVAILABLE, reason="scipy not installed")
    def test_frequency_spectrum(self):
        """Test FFT frequency spectrum analysis."""
        from nodes.audio_nodes import FrequencySpectrumNode
        
        node = FrequencySpectrumNode(0, 0)
        
        # Generate a pure 440Hz tone
        sample_rate = 44100
        duration = 0.5
        n_samples = int(sample_rate * duration)
        samples = [0.5 * math.sin(2 * math.pi * 440 * i / sample_rate) for i in range(n_samples)]
        
        audio = {
            'samples': samples,
            'sample_rate': sample_rate,
            'channels': 1
        }
        
        set_test_input(node, 0, audio, AnyType())
        
        node.compute()
        
        frequencies = node.values["frequencies"]
        magnitudes = node.values["magnitudes"]
        
        assert not frequencies.is_error()
        assert not magnitudes.is_error()
        
        freq_array = frequencies.value
        mag_array = magnitudes.value
        
        assert len(freq_array) == len(mag_array)
        assert len(freq_array) > 0
        
        # Find peak frequency
        max_mag_idx = mag_array.index(max(mag_array))
        peak_freq = freq_array[max_mag_idx]
        
        # Peak should be near 440 Hz (within reasonable tolerance)
        assert 430 <= peak_freq <= 450


class TestCodeGeneration:
    """Test code generation for audio nodes."""
    
    def test_sine_wave_code_gen(self):
        """Test sine wave code generation."""
        node = GenerateSineWaveNode(0, 0)
        
        variable_map = {}
        code = node.generate_code(0, variable_map)
        
        assert "math.sin" in code
        assert "samples" in code
        assert "sample_rate" in code
        assert variable_map[id(node)] is not None
    
    def test_volume_code_gen(self):
        """Test volume adjustment code generation."""
        node = AudioVolumeNode(0, 0)
        
        variable_map = {
            id(node.input_sockets[0]): "input_audio",
            id(node.input_sockets[1]): "gain_value"
        }
        
        code = node.generate_code(0, variable_map)
        
        assert "max(-1.0, min(1.0" in code
        assert "samples" in code


class TestErrorHandling:
    """Test error handling in audio nodes."""
    
    def test_invalid_audio_format(self):
        """Test handling of invalid audio data."""
        node = AudioVolumeNode(0, 0)
        set_test_input(node, 0, "not an audio dict", StringType())
        set_test_input(node, 1, 1.0)
        
        node.compute()
        
        result = node.values["audio"]
        assert result.is_error()
        assert "Invalid audio data" in result.value
    
    def test_missing_scipy_for_fft(self):
        """Test graceful handling when scipy is not available."""
        from nodes.audio_nodes import FrequencySpectrumNode
        
        if SCIPY_AVAILABLE:
            pytest.skip("scipy is available, can't test missing dependency")
        
        node = FrequencySpectrumNode(0, 0)
        audio = {
            'samples': [0.1, 0.2, 0.3],
            'sample_rate': 44100,
            'channels': 1
        }
        set_test_input(node, 0, audio, AnyType())
        
        node.compute()
        
        result = node.values["frequencies"]
        assert result.is_error()
        assert "scipy" in result.value.lower()


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
