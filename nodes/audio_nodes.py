"""
Audio Processing Nodes for ViPr

Provides audio loading, synthesis, analysis, and effects processing.
Uses Python standard library 'wave' module for basic WAV support.
Optional dependencies: numpy (for signal processing), scipy (for FFT), pydub (for MP3/FLAC).
"""

import wave
import struct
import math
from nodes.base import Node
from type_system import TypedValue, IntType, FloatType, StringType, BoolType, AnyType, ArrayType, ErrorType

# Optional dependencies
try:
    import numpy as np
    NUMPY_AVAILABLE = True
except ImportError:
    NUMPY_AVAILABLE = False

try:
    from scipy import signal as scipy_signal
    from scipy.fft import fft, fftfreq
    SCIPY_AVAILABLE = True
except ImportError:
    SCIPY_AVAILABLE = False

try:
    from pydub import AudioSegment
    PYDUB_AVAILABLE = True
except ImportError:
    PYDUB_AVAILABLE = False


# ============================================================================
# Audio Data Structure
# ============================================================================
# Audio data represented as dict:
# {
#     'samples': list of floats [-1.0 to 1.0] or list of lists for stereo,
#     'sample_rate': int (samples per second, e.g., 44100),
#     'channels': int (1 for mono, 2 for stereo)
# }
# ============================================================================


class LoadWavNode(Node):
    """Load WAV audio file using Python's wave module."""
    
    def __init__(self, x, y):
        super().__init__(x, y, 140, 100, "Load WAV")
        self.add_input("file_path", [StringType()])
        self.add_output("audio", [AnyType()])  # Audio dict structure
        self.add_output("duration", [FloatType()])
        self.add_output("sample_rate", [IntType()])
        self.add_output("channels", [IntType()])
        self._update_socket_positions()
    
    def compute(self):
        error, file_path = self.get_inputs_safely(0, defaults=[""])
        if error:
            self.values["audio"] = error
            self.values["duration"] = error
            self.values["sample_rate"] = error
            self.values["channels"] = error
            return
        
        try:
            with wave.open(file_path, 'rb') as wav_file:
                n_channels = wav_file.getnchannels()
                sample_width = wav_file.getsampwidth()
                sample_rate = wav_file.getframerate()
                n_frames = wav_file.getnframes()
                
                # Read raw audio data
                raw_data = wav_file.readframes(n_frames)
                
                # Convert to normalized floats [-1.0, 1.0]
                if sample_width == 1:  # 8-bit unsigned
                    samples = [b / 128.0 - 1.0 for b in raw_data]
                elif sample_width == 2:  # 16-bit signed
                    samples = list(struct.unpack(f'<{n_frames * n_channels}h', raw_data))
                    samples = [s / 32768.0 for s in samples]
                elif sample_width == 4:  # 32-bit signed
                    samples = list(struct.unpack(f'<{n_frames * n_channels}i', raw_data))
                    samples = [s / 2147483648.0 for s in samples]
                else:
                    error_msg = f"Unsupported sample width: {sample_width} bytes"
                    error_val = TypedValue(error_msg, ErrorType())
                    self.values["audio"] = error_val
                    self.values["duration"] = error_val
                    self.values["sample_rate"] = error_val
                    self.values["channels"] = error_val
                    return
                
                # Restructure for stereo (separate channels)
                if n_channels == 2:
                    left = samples[0::2]
                    right = samples[1::2]
                    samples = [left, right]
                
                audio_data = {
                    'samples': samples,
                    'sample_rate': sample_rate,
                    'channels': n_channels
                }
                
                duration = n_frames / sample_rate
                
                self.set_output_safely("audio", audio_data, AnyType())
                self.set_output_safely("duration", duration, FloatType())
                self.set_output_safely("sample_rate", sample_rate, IntType())
                self.set_output_safely("channels", n_channels, IntType())
        
        except FileNotFoundError:
            error_msg = f"Audio file not found: {file_path}"
            error_val = TypedValue(error_msg, ErrorType())
            self.values["audio"] = error_val
            self.values["duration"] = error_val
            self.values["sample_rate"] = error_val
            self.values["channels"] = error_val
        except Exception as e:
            error_msg = f"Error loading WAV: {str(e)}"
            error_val = TypedValue(error_msg, ErrorType())
            self.values["audio"] = error_val
            self.values["duration"] = error_val
            self.values["sample_rate"] = error_val
            self.values["channels"] = error_val
    
    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        file_path_var = variable_map.get(self.input_sockets[0].get('connected_to'), '""')
        
        output_var = f"audio_{id(self)}"
        duration_var = f"duration_{id(self)}"
        sample_rate_var = f"sample_rate_{id(self)}"
        channels_var = f"channels_{id(self)}"
        
        variable_map[id(self)] = output_var
        
        code = f"{indent}# Load WAV file\n"
        code += f"{indent}import wave\n"
        code += f"{indent}import struct\n"
        code += f"{indent}with wave.open({file_path_var}, 'rb') as wav_file:\n"
        code += f"{indent}    n_channels = wav_file.getnchannels()\n"
        code += f"{indent}    sample_width = wav_file.getsampwidth()\n"
        code += f"{indent}    {sample_rate_var} = wav_file.getframerate()\n"
        code += f"{indent}    n_frames = wav_file.getnframes()\n"
        code += f"{indent}    raw_data = wav_file.readframes(n_frames)\n"
        code += f"{indent}    if sample_width == 2:\n"
        code += f"{indent}        samples = list(struct.unpack(f'<{{n_frames * n_channels}}h', raw_data))\n"
        code += f"{indent}        samples = [s / 32768.0 for s in samples]\n"
        code += f"{indent}    if n_channels == 2:\n"
        code += f"{indent}        samples = [samples[0::2], samples[1::2]]\n"
        code += f"{indent}    {output_var} = {{'samples': samples, 'sample_rate': {sample_rate_var}, 'channels': n_channels}}\n"
        code += f"{indent}    {duration_var} = n_frames / {sample_rate_var}\n"
        code += f"{indent}    {channels_var} = n_channels\n"
        return code


class SaveWavNode(Node):
    """Save audio data to WAV file."""
    
    def __init__(self, x, y):
        super().__init__(x, y, 140, 100, "Save WAV")
        self.add_input("audio", [AnyType()])
        self.add_input("file_path", [StringType()])
        self.add_output("success", [BoolType()])
        self.add_output("message", [StringType()])
        self._update_socket_positions()
    
    def compute(self):
        error, audio_data, file_path = self.get_inputs_safely(0, 1, defaults=[None, "output.wav"])
        if error:
            self.values["success"] = error
            self.values["message"] = error
            return
        
        if not isinstance(audio_data, dict) or 'samples' not in audio_data:
            error_msg = "Invalid audio data format"
            error_val = TypedValue(error_msg, ErrorType())
            self.values["success"] = error_val
            self.values["message"] = error_val
            return
        
        try:
            samples = audio_data['samples']
            sample_rate = audio_data.get('sample_rate', 44100)
            channels = audio_data.get('channels', 1)
            
            # Convert normalized floats back to 16-bit integers
            if channels == 2 and isinstance(samples[0], list):
                # Interleave stereo channels
                interleaved = []
                for i in range(len(samples[0])):
                    interleaved.append(int(max(-1.0, min(1.0, samples[0][i])) * 32767))
                    if i < len(samples[1]):
                        interleaved.append(int(max(-1.0, min(1.0, samples[1][i])) * 32767))
                samples_int = interleaved
            else:
                # Mono
                if isinstance(samples[0], list):
                    samples = samples[0]
                samples_int = [int(max(-1.0, min(1.0, s)) * 32767) for s in samples]
            
            # Pack as binary
            packed_data = struct.pack(f'<{len(samples_int)}h', *samples_int)
            
            with wave.open(file_path, 'wb') as wav_file:
                wav_file.setnchannels(channels)
                wav_file.setsampwidth(2)  # 16-bit
                wav_file.setframerate(sample_rate)
                wav_file.writeframes(packed_data)
            
            self.set_output_safely("success", True, BoolType())
            self.set_output_safely("message", f"Saved to {file_path}", StringType())
        
        except Exception as e:
            self.set_output_safely("success", False, BoolType())
            self.set_output_safely("message", f"Error saving WAV: {str(e)}", StringType())
    
    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        audio_var = variable_map.get(self.input_sockets[0].get('connected_to'), "None")
        file_path_var = variable_map.get(self.input_sockets[1].get('connected_to'), '"output.wav"')
        
        code = f"{indent}# Save WAV file\n"
        code += f"{indent}import wave, struct\n"
        code += f"{indent}samples_int = [int(max(-1.0, min(1.0, s)) * 32767) for s in {audio_var}['samples']]\n"
        code += f"{indent}packed_data = struct.pack(f'<{{len(samples_int)}}h', *samples_int)\n"
        code += f"{indent}with wave.open({file_path_var}, 'wb') as wf:\n"
        code += f"{indent}    wf.setnchannels({audio_var}['channels'])\n"
        code += f"{indent}    wf.setsampwidth(2)\n"
        code += f"{indent}    wf.setframerate({audio_var}['sample_rate'])\n"
        code += f"{indent}    wf.writeframes(packed_data)\n"
        return code


class GenerateSineWaveNode(Node):
    """Generate sine wave audio."""
    
    def __init__(self, x, y):
        super().__init__(x, y, 150, 100, "Generate Sine")
        self.add_input("frequency", [IntType(), FloatType()])
        self.add_input("duration", [IntType(), FloatType()])
        self.add_input("sample_rate", [IntType()])
        self.add_input("amplitude", [FloatType()])
        self.add_output("audio", [AnyType()])
        self._update_socket_positions()
    
    def compute(self):
        error, frequency, duration, sample_rate, amplitude = self.get_inputs_safely(
            0, 1, 2, 3, defaults=[440.0, 1.0, 44100, 0.5]
        )
        if error:
            self.values["audio"] = error
            return
        
        n_samples = int(sample_rate * duration)
        samples = []
        
        for i in range(n_samples):
            t = i / sample_rate
            sample = amplitude * math.sin(2 * math.pi * frequency * t)
            samples.append(sample)
        
        audio_data = {
            'samples': samples,
            'sample_rate': sample_rate,
            'channels': 1
        }
        
        self.set_output_safely("audio", audio_data, AnyType())
    
    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        freq_var = variable_map.get(self.input_sockets[0].get('connected_to'), '440.0')
        dur_var = variable_map.get(self.input_sockets[1].get('connected_to'), '1.0')
        sr_var = variable_map.get(self.input_sockets[2].get('connected_to'), '44100')
        amp_var = variable_map.get(self.input_sockets[3].get('connected_to'), '0.5')
        
        output_var = f"audio_{id(self)}"
        variable_map[id(self)] = output_var
        
        code = f"{indent}# Generate sine wave\n"
        code += f"{indent}import math\n"
        code += f"{indent}n_samples = int({sr_var} * {dur_var})\n"
        code += f"{indent}samples = [{amp_var} * math.sin(2 * math.pi * {freq_var} * i / {sr_var}) for i in range(n_samples)]\n"
        code += f"{indent}{output_var} = {{'samples': samples, 'sample_rate': {sr_var}, 'channels': 1}}\n"
        return code


class GenerateSquareWaveNode(Node):
    """Generate square wave audio."""
    
    def __init__(self, x, y):
        super().__init__(x, y, 160, 100, "Generate Square")
        self.add_input("frequency", [IntType(), FloatType()])
        self.add_input("duration", [IntType(), FloatType()])
        self.add_input("sample_rate", [IntType()])
        self.add_input("amplitude", [FloatType()])
        self.add_output("audio", [AnyType()])
        self._update_socket_positions()
    
    def compute(self):
        error, frequency, duration, sample_rate, amplitude = self.get_inputs_safely(
            0, 1, 2, 3, defaults=[440.0, 1.0, 44100, 0.5]
        )
        if error:
            self.values["audio"] = error
            return
        
        n_samples = int(sample_rate * duration)
        samples = []
        
        for i in range(n_samples):
            t = i / sample_rate
            # Square wave: +amplitude or -amplitude based on sine wave sign
            sample = amplitude if math.sin(2 * math.pi * frequency * t) >= 0 else -amplitude
            samples.append(sample)
        
        audio_data = {
            'samples': samples,
            'sample_rate': sample_rate,
            'channels': 1
        }
        
        self.set_output_safely("audio", audio_data, AnyType())
    
    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        freq_var = variable_map.get(self.input_sockets[0].get('connected_to'), '440.0')
        dur_var = variable_map.get(self.input_sockets[1].get('connected_to'), '1.0')
        sr_var = variable_map.get(self.input_sockets[2].get('connected_to'), '44100')
        amp_var = variable_map.get(self.input_sockets[3].get('connected_to'), '0.5')
        
        output_var = f"audio_{id(self)}"
        variable_map[id(self)] = output_var
        
        code = f"{indent}# Generate square wave\n"
        code += f"{indent}import math\n"
        code += f"{indent}n_samples = int({sr_var} * {dur_var})\n"
        code += f"{indent}samples = [{amp_var} if math.sin(2 * math.pi * {freq_var} * i / {sr_var}) >= 0 else -{amp_var} for i in range(n_samples)]\n"
        code += f"{indent}{output_var} = {{'samples': samples, 'sample_rate': {sr_var}, 'channels': 1}}\n"
        return code


class GenerateSawtoothWaveNode(Node):
    """Generate sawtooth wave audio."""
    
    def __init__(self, x, y):
        super().__init__(x, y, 170, 100, "Generate Sawtooth")
        self.add_input("frequency", [IntType(), FloatType()])
        self.add_input("duration", [IntType(), FloatType()])
        self.add_input("sample_rate", [IntType()])
        self.add_input("amplitude", [FloatType()])
        self.add_output("audio", [AnyType()])
        self._update_socket_positions()
    
    def compute(self):
        error, frequency, duration, sample_rate, amplitude = self.get_inputs_safely(
            0, 1, 2, 3, defaults=[440.0, 1.0, 44100, 0.5]
        )
        if error:
            self.values["audio"] = error
            return
        
        n_samples = int(sample_rate * duration)
        samples = []
        
        for i in range(n_samples):
            t = i / sample_rate
            # Sawtooth wave: linear ramp from -amplitude to +amplitude
            phase = (frequency * t) % 1.0
            sample = amplitude * (2 * phase - 1)
            samples.append(sample)
        
        audio_data = {
            'samples': samples,
            'sample_rate': sample_rate,
            'channels': 1
        }
        
        self.set_output_safely("audio", audio_data, AnyType())
    
    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        freq_var = variable_map.get(self.input_sockets[0].get('connected_to'), '440.0')
        dur_var = variable_map.get(self.input_sockets[1].get('connected_to'), '1.0')
        sr_var = variable_map.get(self.input_sockets[2].get('connected_to'), '44100')
        amp_var = variable_map.get(self.input_sockets[3].get('connected_to'), '0.5')
        
        output_var = f"audio_{id(self)}"
        variable_map[id(self)] = output_var
        
        code = f"{indent}# Generate sawtooth wave\n"
        code += f"{indent}n_samples = int({sr_var} * {dur_var})\n"
        code += f"{indent}samples = [{amp_var} * (2 * (({freq_var} * i / {sr_var}) % 1.0) - 1) for i in range(n_samples)]\n"
        code += f"{indent}{output_var} = {{'samples': samples, 'sample_rate': {sr_var}, 'channels': 1}}\n"
        return code


class AudioVolumeNode(Node):
    """Adjust audio volume (gain)."""
    
    def __init__(self, x, y):
        super().__init__(x, y, 140, 100, "Audio Volume")
        self.add_input("audio", [AnyType()])
        self.add_input("gain", [FloatType()])  # Multiplier (1.0 = no change, 2.0 = double, 0.5 = half)
        self.add_output("audio", [AnyType()])
        self._update_socket_positions()
    
    def compute(self):
        error, audio_data, gain = self.get_inputs_safely(0, 1, defaults=[None, 1.0])
        if error:
            self.values["audio"] = error
            return
        
        if not isinstance(audio_data, dict) or 'samples' not in audio_data:
            error_msg = "Invalid audio data format"
            self.values["audio"] = TypedValue(error_msg, ErrorType())
            return
        
        samples = audio_data['samples']
        
        # Apply gain to samples
        if isinstance(samples[0], list):
            # Stereo
            adjusted_samples = [
                [max(-1.0, min(1.0, s * gain)) for s in samples[0]],
                [max(-1.0, min(1.0, s * gain)) for s in samples[1]]
            ]
        else:
            # Mono
            adjusted_samples = [max(-1.0, min(1.0, s * gain)) for s in samples]
        
        output_audio = {
            'samples': adjusted_samples,
            'sample_rate': audio_data.get('sample_rate', 44100),
            'channels': audio_data.get('channels', 1)
        }
        
        self.set_output_safely("audio", output_audio, AnyType())
    
    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        audio_var = variable_map.get(self.input_sockets[0].get('connected_to'), "None")
        gain_var = variable_map.get(self.input_sockets[1].get('connected_to'), '1.0')
        
        output_var = f"audio_{id(self)}"
        variable_map[id(self)] = output_var
        
        code = f"{indent}# Adjust audio volume\n"
        code += f"{indent}adjusted_samples = [max(-1.0, min(1.0, s * {gain_var})) for s in {audio_var}['samples']]\n"
        code += f"{indent}{output_var} = {{'samples': adjusted_samples, 'sample_rate': {audio_var}['sample_rate'], 'channels': {audio_var}['channels']}}\n"
        return code


class NormalizeAudioNode(Node):
    """Normalize audio to maximum amplitude without clipping."""
    
    def __init__(self, x, y):
        super().__init__(x, y, 160, 100, "Normalize Audio")
        self.add_input("audio", [AnyType()])
        self.add_input("target_peak", [FloatType()])  # Target peak level (0.0-1.0)
        self.add_output("audio", [AnyType()])
        self._update_socket_positions()
    
    def compute(self):
        error, audio_data, target_peak = self.get_inputs_safely(0, 1, defaults=[None, 1.0])
        if error:
            self.values["audio"] = error
            return
        
        if not isinstance(audio_data, dict) or 'samples' not in audio_data:
            error_msg = "Invalid audio data format"
            self.values["audio"] = TypedValue(error_msg, ErrorType())
            return
        
        samples = audio_data['samples']
        
        # Find peak amplitude
        if isinstance(samples[0], list):
            # Stereo
            peak = max(max(abs(s) for s in samples[0]), max(abs(s) for s in samples[1]))
        else:
            # Mono
            peak = max(abs(s) for s in samples)
        
        if peak == 0:
            self.set_output_safely("audio", audio_data, AnyType())
            return
        
        # Calculate gain to reach target peak
        gain = target_peak / peak
        
        # Apply normalization
        if isinstance(samples[0], list):
            normalized_samples = [
                [s * gain for s in samples[0]],
                [s * gain for s in samples[1]]
            ]
        else:
            normalized_samples = [s * gain for s in samples]
        
        output_audio = {
            'samples': normalized_samples,
            'sample_rate': audio_data.get('sample_rate', 44100),
            'channels': audio_data.get('channels', 1)
        }
        
        self.set_output_safely("audio", output_audio, AnyType())
    
    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        audio_var = variable_map.get(self.input_sockets[0].get('connected_to'), "None")
        target_var = variable_map.get(self.input_sockets[1].get('connected_to'), '1.0')
        
        output_var = f"audio_{id(self)}"
        variable_map[id(self)] = output_var
        
        code = f"{indent}# Normalize audio\n"
        code += f"{indent}peak = max(abs(s) for s in {audio_var}['samples'])\n"
        code += f"{indent}gain = {target_var} / peak if peak > 0 else 1.0\n"
        code += f"{indent}normalized_samples = [s * gain for s in {audio_var}['samples']]\n"
        code += f"{indent}{output_var} = {{'samples': normalized_samples, 'sample_rate': {audio_var}['sample_rate'], 'channels': {audio_var}['channels']}}\n"
        return code


class MixAudioNode(Node):
    """Mix two audio tracks together."""
    
    def __init__(self, x, y):
        super().__init__(x, y, 140, 100, "Mix Audio")
        self.add_input("audio1", [AnyType()])
        self.add_input("audio2", [AnyType()])
        self.add_input("ratio", [FloatType()])  # Mix ratio: 0.0=only audio1, 1.0=only audio2, 0.5=equal
        self.add_output("audio", [AnyType()])
        self._update_socket_positions()
    
    def compute(self):
        error, audio1, audio2, ratio = self.get_inputs_safely(0, 1, 2, defaults=[None, None, 0.5])
        if error:
            self.values["audio"] = error
            return
        
        if not isinstance(audio1, dict) or 'samples' not in audio1:
            error_msg = "Invalid audio1 data format"
            self.values["audio"] = TypedValue(error_msg, ErrorType())
            return
        
        if not isinstance(audio2, dict) or 'samples' not in audio2:
            error_msg = "Invalid audio2 data format"
            self.values["audio"] = TypedValue(error_msg, ErrorType())
            return
        
        samples1 = audio1['samples']
        samples2 = audio2['samples']
        
        # Ensure mono for simplicity (stereo mixing would be more complex)
        if isinstance(samples1[0], list):
            samples1 = samples1[0]
        if isinstance(samples2[0], list):
            samples2 = samples2[0]
        
        # Mix samples (use shorter length)
        min_len = min(len(samples1), len(samples2))
        mixed_samples = []
        
        for i in range(min_len):
            mixed = samples1[i] * (1 - ratio) + samples2[i] * ratio
            mixed = max(-1.0, min(1.0, mixed))  # Clamp
            mixed_samples.append(mixed)
        
        output_audio = {
            'samples': mixed_samples,
            'sample_rate': audio1.get('sample_rate', 44100),
            'channels': 1
        }
        
        self.set_output_safely("audio", output_audio, AnyType())
    
    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        audio1_var = variable_map.get(self.input_sockets[0].get('connected_to'), "None")
        audio2_var = variable_map.get(self.input_sockets[1].get('connected_to'), "None")
        ratio_var = variable_map.get(self.input_sockets[2].get('connected_to'), '0.5')
        
        output_var = f"audio_{id(self)}"
        variable_map[id(self)] = output_var
        
        code = f"{indent}# Mix audio\n"
        code += f"{indent}min_len = min(len({audio1_var}['samples']), len({audio2_var}['samples']))\n"
        code += f"{indent}mixed = [max(-1.0, min(1.0, {audio1_var}['samples'][i] * (1-{ratio_var}) + {audio2_var}['samples'][i] * {ratio_var})) for i in range(min_len)]\n"
        code += f"{indent}{output_var} = {{'samples': mixed, 'sample_rate': {audio1_var}['sample_rate'], 'channels': 1}}\n"
        return code


class AudioSliceNode(Node):
    """Extract a portion of audio by time range."""
    
    def __init__(self, x, y):
        super().__init__(x, y, 140, 100, "Audio Slice")
        self.add_input("audio", [AnyType()])
        self.add_input("start_time", [FloatType()])  # Seconds
        self.add_input("end_time", [FloatType()])    # Seconds
        self.add_output("audio", [AnyType()])
        self._update_socket_positions()
    
    def compute(self):
        error, audio_data, start_time, end_time = self.get_inputs_safely(
            0, 1, 2, defaults=[None, 0.0, 1.0]
        )
        if error:
            self.values["audio"] = error
            return
        
        if not isinstance(audio_data, dict) or 'samples' not in audio_data:
            error_msg = "Invalid audio data format"
            self.values["audio"] = TypedValue(error_msg, ErrorType())
            return
        
        samples = audio_data['samples']
        sample_rate = audio_data.get('sample_rate', 44100)
        
        # Convert time to sample indices
        start_idx = int(start_time * sample_rate)
        end_idx = int(end_time * sample_rate)
        
        # Extract slice
        if isinstance(samples[0], list):
            # Stereo
            sliced_samples = [
                samples[0][start_idx:end_idx],
                samples[1][start_idx:end_idx]
            ]
        else:
            # Mono
            sliced_samples = samples[start_idx:end_idx]
        
        output_audio = {
            'samples': sliced_samples,
            'sample_rate': sample_rate,
            'channels': audio_data.get('channels', 1)
        }
        
        self.set_output_safely("audio", output_audio, AnyType())
    
    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        audio_var = variable_map.get(self.input_sockets[0].get('connected_to'), "None")
        start_var = variable_map.get(self.input_sockets[1].get('connected_to'), '0.0')
        end_var = variable_map.get(self.input_sockets[2].get('connected_to'), '1.0')
        
        output_var = f"audio_{id(self)}"
        variable_map[id(self)] = output_var
        
        code = f"{indent}# Slice audio\n"
        code += f"{indent}start_idx = int({start_var} * {audio_var}['sample_rate'])\n"
        code += f"{indent}end_idx = int({end_var} * {audio_var}['sample_rate'])\n"
        code += f"{indent}sliced = {audio_var}['samples'][start_idx:end_idx]\n"
        code += f"{indent}{output_var} = {{'samples': sliced, 'sample_rate': {audio_var}['sample_rate'], 'channels': {audio_var}['channels']}}\n"
        return code


class FrequencySpectrumNode(Node):
    """Compute frequency spectrum using FFT (requires scipy)."""
    
    def __init__(self, x, y):
        super().__init__(x, y, 180, 100, "Frequency Spectrum")
        self.add_input("audio", [AnyType()])
        self.add_output("frequencies", [ArrayType()])  # Array of frequency values
        self.add_output("magnitudes", [ArrayType()])   # Array of magnitude values
        self._update_socket_positions()
    
    def compute(self):
        if not SCIPY_AVAILABLE:
            error_msg = "scipy library required. Install with: pip install scipy"
            error_val = TypedValue(error_msg, ErrorType())
            self.values["frequencies"] = error_val
            self.values["magnitudes"] = error_val
            return
        
        error, audio_data = self.get_inputs_safely(0, defaults=[None])
        if error:
            self.values["frequencies"] = error
            self.values["magnitudes"] = error
            return
        
        if not isinstance(audio_data, dict) or 'samples' not in audio_data:
            error_msg = "Invalid audio data format"
            error_val = TypedValue(error_msg, ErrorType())
            self.values["frequencies"] = error_val
            self.values["magnitudes"] = error_val
            return
        
        samples = audio_data['samples']
        sample_rate = audio_data.get('sample_rate', 44100)
        
        # Use mono (first channel if stereo)
        if isinstance(samples[0], list):
            samples = samples[0]
        
        # Compute FFT
        n = len(samples)
        fft_result = fft(samples)
        frequencies = fftfreq(n, 1/sample_rate)
        
        # Only take positive frequencies
        positive_freqs = frequencies[:n//2]
        magnitudes = [abs(fft_result[i]) for i in range(n//2)]
        
        self.set_output_safely("frequencies", list(positive_freqs), ArrayType())
        self.set_output_safely("magnitudes", magnitudes, ArrayType())
    
    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        audio_var = variable_map.get(self.input_sockets[0].get('connected_to'), "None")
        
        freq_var = f"frequencies_{id(self)}"
        mag_var = f"magnitudes_{id(self)}"
        variable_map[id(self)] = freq_var
        
        code = f"{indent}# Compute frequency spectrum\n"
        code += f"{indent}from scipy.fft import fft, fftfreq\n"
        code += f"{indent}n = len({audio_var}['samples'])\n"
        code += f"{indent}fft_result = fft({audio_var}['samples'])\n"
        code += f"{indent}{freq_var} = list(fftfreq(n, 1/{audio_var}['sample_rate'])[:n//2])\n"
        code += f"{indent}{mag_var} = [abs(fft_result[i]) for i in range(n//2)]\n"
        return code


class SimpleEchoNode(Node):
    """Apply simple echo/delay effect to audio."""
    
    def __init__(self, x, y):
        super().__init__(x, y, 140, 100, "Echo Effect")
        self.add_input("audio", [AnyType()])
        self.add_input("delay_time", [FloatType()])    # Delay in seconds
        self.add_input("decay", [FloatType()])         # Echo decay factor (0.0-1.0)
        self.add_output("audio", [AnyType()])
        self._update_socket_positions()
    
    def compute(self):
        error, audio_data, delay_time, decay = self.get_inputs_safely(
            0, 1, 2, defaults=[None, 0.3, 0.5]
        )
        if error:
            self.values["audio"] = error
            return
        
        if not isinstance(audio_data, dict) or 'samples' not in audio_data:
            error_msg = "Invalid audio data format"
            self.values["audio"] = TypedValue(error_msg, ErrorType())
            return
        
        samples = audio_data['samples']
        sample_rate = audio_data.get('sample_rate', 44100)
        
        # Use mono
        if isinstance(samples[0], list):
            samples = samples[0]
        
        # Calculate delay in samples
        delay_samples = int(delay_time * sample_rate)
        
        # Create output with echo
        output_samples = list(samples)  # Copy original
        
        for i in range(delay_samples, len(samples)):
            echo_sample = samples[i - delay_samples] * decay
            output_samples[i] = max(-1.0, min(1.0, output_samples[i] + echo_sample))
        
        output_audio = {
            'samples': output_samples,
            'sample_rate': sample_rate,
            'channels': 1
        }
        
        self.set_output_safely("audio", output_audio, AnyType())
    
    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        audio_var = variable_map.get(self.input_sockets[0].get('connected_to'), "None")
        delay_var = variable_map.get(self.input_sockets[1].get('connected_to'), '0.3')
        decay_var = variable_map.get(self.input_sockets[2].get('connected_to'), '0.5')
        
        output_var = f"audio_{id(self)}"
        variable_map[id(self)] = output_var
        
        code = f"{indent}# Apply echo effect\n"
        code += f"{indent}delay_samples = int({delay_var} * {audio_var}['sample_rate'])\n"
        code += f"{indent}output = list({audio_var}['samples'])\n"
        code += f"{indent}for i in range(delay_samples, len(output)):\n"
        code += f"{indent}    output[i] = max(-1.0, min(1.0, output[i] + output[i-delay_samples] * {decay_var}))\n"
        code += f"{indent}{output_var} = {{'samples': output, 'sample_rate': {audio_var}['sample_rate'], 'channels': 1}}\n"
        return code


class GetAudioInfoNode(Node):
    """Extract metadata from audio data."""
    
    def __init__(self, x, y):
        super().__init__(x, y, 130, 100, "Audio Info")
        self.add_input("audio", [AnyType()])
        self.add_output("duration", [FloatType()])
        self.add_output("sample_rate", [IntType()])
        self.add_output("channels", [IntType()])
        self.add_output("num_samples", [IntType()])
        self._update_socket_positions()
    
    def compute(self):
        error, audio_data = self.get_inputs_safely(0, defaults=[None])
        if error:
            self.values["duration"] = error
            self.values["sample_rate"] = error
            self.values["channels"] = error
            self.values["num_samples"] = error
            return
        
        if not isinstance(audio_data, dict) or 'samples' not in audio_data:
            error_msg = "Invalid audio data format"
            error_val = TypedValue(error_msg, ErrorType())
            self.values["duration"] = error_val
            self.values["sample_rate"] = error_val
            self.values["channels"] = error_val
            self.values["num_samples"] = error_val
            return
        
        samples = audio_data['samples']
        sample_rate = audio_data.get('sample_rate', 44100)
        channels = audio_data.get('channels', 1)
        
        # Get number of samples
        if isinstance(samples[0], list):
            num_samples = len(samples[0])
        else:
            num_samples = len(samples)
        
        duration = num_samples / sample_rate
        
        self.set_output_safely("duration", duration, FloatType())
        self.set_output_safely("sample_rate", sample_rate, IntType())
        self.set_output_safely("channels", channels, IntType())
        self.set_output_safely("num_samples", num_samples, IntType())
    
    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        audio_var = variable_map.get(self.input_sockets[0].get('connected_to'), "None")
        
        dur_var = f"duration_{id(self)}"
        sr_var = f"sample_rate_{id(self)}"
        ch_var = f"channels_{id(self)}"
        ns_var = f"num_samples_{id(self)}"
        
        variable_map[id(self)] = dur_var
        
        code = f"{indent}# Get audio info\n"
        code += f"{indent}{sr_var} = {audio_var}['sample_rate']\n"
        code += f"{indent}{ch_var} = {audio_var}['channels']\n"
        code += f"{indent}{ns_var} = len({audio_var}['samples'])\n"
        code += f"{indent}{dur_var} = {ns_var} / {sr_var}\n"
        return code

