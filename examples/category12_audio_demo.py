"""
Category 12 Audio Processing Demo

Demonstrates audio synthesis, effects, and analysis capabilities.
Generates several example audio files showcasing different waveforms and effects.
"""

import os
import sys
import math
import wave
import struct

# Ensure we can import from parent directory
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from nodes.audio_nodes import (
    GenerateSineWaveNode, GenerateSquareWaveNode, GenerateSawtoothWaveNode,
    AudioVolumeNode, NormalizeAudioNode, MixAudioNode, SimpleEchoNode,
    SaveWavNode, GetAudioInfoNode
)
from type_system import TypedValue, FloatType, IntType, StringType, AnyType


def set_input(node, index, value, value_type=None):
    """Helper to set node inputs for testing."""
    if value_type is None:
        if isinstance(value, int):
            value_type = IntType()
        elif isinstance(value, float):
            value_type = FloatType()
        elif isinstance(value, str):
            value_type = StringType()
        else:
            value_type = AnyType()
    
    class MockNode:
        def __init__(self, val):
            self.values = {"output": TypedValue(val, value_type)}
    
    mock = MockNode(value)
    node.input_sockets[index]['connection'] = {
        'source_node': mock,
        'source_socket': {'name': 'output'}
    }


def demo_waveform_generation():
    """Generate and save different waveforms."""
    print("=== Waveform Generation Demo ===")
    
    output_dir = "audio_demos"
    os.makedirs(output_dir, exist_ok=True)
    
    waveforms = [
        ("sine", GenerateSineWaveNode, 440.0),
        ("square", GenerateSquareWaveNode, 440.0),
        ("sawtooth", GenerateSawtoothWaveNode, 440.0),
    ]
    
    for name, NodeClass, freq in waveforms:
        print(f"\nGenerating {name} wave at {freq} Hz...")
        
        # Generate waveform
        gen_node = NodeClass(0, 0)
        set_input(gen_node, 0, freq)      # frequency
        set_input(gen_node, 1, 2.0)       # duration
        set_input(gen_node, 2, 44100)     # sample_rate
        set_input(gen_node, 3, 0.5)       # amplitude
        gen_node.compute()
        
        audio = gen_node.values["audio"].value
        
        # Save to file
        save_node = SaveWavNode(0, 0)
        set_input(save_node, 0, audio, AnyType())
        set_input(save_node, 1, f"{output_dir}/{name}_440hz.wav")
        save_node.compute()
        
        success = save_node.values["success"].value
        message = save_node.values["message"].value
        print(f"  {message}")
        
        # Get audio info
        info_node = GetAudioInfoNode(0, 0)
        set_input(info_node, 0, audio, AnyType())
        info_node.compute()
        
        duration = info_node.values["duration"].value
        sample_rate = info_node.values["sample_rate"].value
        channels = info_node.values["channels"].value
        print(f"  Duration: {duration:.2f}s, Sample Rate: {sample_rate} Hz, Channels: {channels}")


def demo_audio_effects():
    """Demonstrate audio effects processing."""
    print("\n=== Audio Effects Demo ===")
    
    output_dir = "audio_demos"
    
    # Generate base sine wave
    print("\nGenerating base tone...")
    gen_node = GenerateSineWaveNode(0, 0)
    set_input(gen_node, 0, 440.0)
    set_input(gen_node, 1, 3.0)
    set_input(gen_node, 2, 44100)
    set_input(gen_node, 3, 0.3)
    gen_node.compute()
    base_audio = gen_node.values["audio"].value
    
    # Effect 1: Volume increase
    print("\nApplying volume increase (2x)...")
    vol_node = AudioVolumeNode(0, 0)
    set_input(vol_node, 0, base_audio, AnyType())
    set_input(vol_node, 1, 2.0)
    vol_node.compute()
    loud_audio = vol_node.values["audio"].value
    
    save_node = SaveWavNode(0, 0)
    set_input(save_node, 0, loud_audio, AnyType())
    set_input(save_node, 1, f"{output_dir}/loud_tone.wav")
    save_node.compute()
    print(f"  {save_node.values['message'].value}")
    
    # Effect 2: Normalization
    print("\nNormalizing audio...")
    norm_node = NormalizeAudioNode(0, 0)
    set_input(norm_node, 0, base_audio, AnyType())
    set_input(norm_node, 1, 1.0)
    norm_node.compute()
    norm_audio = norm_node.values["audio"].value
    
    save_node = SaveWavNode(0, 0)
    set_input(save_node, 0, norm_audio, AnyType())
    set_input(save_node, 1, f"{output_dir}/normalized_tone.wav")
    save_node.compute()
    print(f"  {save_node.values['message'].value}")
    
    # Effect 3: Echo
    print("\nApplying echo effect (0.4s delay, 0.5 decay)...")
    echo_node = SimpleEchoNode(0, 0)
    set_input(echo_node, 0, base_audio, AnyType())
    set_input(echo_node, 1, 0.4)  # delay
    set_input(echo_node, 2, 0.5)  # decay
    echo_node.compute()
    echo_audio = echo_node.values["audio"].value
    
    save_node = SaveWavNode(0, 0)
    set_input(save_node, 0, echo_audio, AnyType())
    set_input(save_node, 1, f"{output_dir}/echo_tone.wav")
    save_node.compute()
    print(f"  {save_node.values['message'].value}")


def demo_mixing():
    """Demonstrate mixing two audio tracks."""
    print("\n=== Audio Mixing Demo ===")
    
    output_dir = "audio_demos"
    
    # Generate two different tones
    print("\nGenerating 440 Hz sine wave...")
    sine_node = GenerateSineWaveNode(0, 0)
    set_input(sine_node, 0, 440.0)
    set_input(sine_node, 1, 2.0)
    set_input(sine_node, 2, 44100)
    set_input(sine_node, 3, 0.5)
    sine_node.compute()
    sine_audio = sine_node.values["audio"].value
    
    print("Generating 554 Hz square wave (C# above A)...")
    square_node = GenerateSquareWaveNode(0, 0)
    set_input(square_node, 0, 554.37)  # C# above A
    set_input(square_node, 1, 2.0)
    set_input(square_node, 2, 44100)
    set_input(square_node, 3, 0.5)
    square_node.compute()
    square_audio = square_node.values["audio"].value
    
    # Mix them
    print("\nMixing tones (50/50)...")
    mix_node = MixAudioNode(0, 0)
    set_input(mix_node, 0, sine_audio, AnyType())
    set_input(mix_node, 1, square_audio, AnyType())
    set_input(mix_node, 2, 0.5)  # equal mix
    mix_node.compute()
    mixed_audio = mix_node.values["audio"].value
    
    save_node = SaveWavNode(0, 0)
    set_input(save_node, 0, mixed_audio, AnyType())
    set_input(save_node, 1, f"{output_dir}/mixed_chord.wav")
    save_node.compute()
    print(f"  {save_node.values['message'].value}")


def demo_musical_scale():
    """Generate a musical scale."""
    print("\n=== Musical Scale Demo ===")
    
    output_dir = "audio_demos"
    
    # C major scale frequencies
    notes = [
        ("C4", 261.63),
        ("D4", 293.66),
        ("E4", 329.63),
        ("F4", 349.23),
        ("G4", 392.00),
        ("A4", 440.00),
        ("B4", 493.88),
        ("C5", 523.25),
    ]
    
    print("\nGenerating C major scale...")
    all_samples = []
    sample_rate = 44100
    
    for note_name, freq in notes:
        gen_node = GenerateSineWaveNode(0, 0)
        set_input(gen_node, 0, freq)
        set_input(gen_node, 1, 0.4)      # Short notes
        set_input(gen_node, 2, sample_rate)
        set_input(gen_node, 3, 0.4)
        gen_node.compute()
        
        audio = gen_node.values["audio"].value
        all_samples.extend(audio['samples'])
        print(f"  {note_name}: {freq:.2f} Hz")
    
    # Save combined scale
    scale_audio = {
        'samples': all_samples,
        'sample_rate': sample_rate,
        'channels': 1
    }
    
    save_node = SaveWavNode(0, 0)
    set_input(save_node, 0, scale_audio, AnyType())
    set_input(save_node, 1, f"{output_dir}/c_major_scale.wav")
    save_node.compute()
    print(f"\n{save_node.values['message'].value}")


def demo_frequency_analysis():
    """Demonstrate frequency spectrum analysis."""
    print("\n=== Frequency Analysis Demo ===")
    
    try:
        from nodes.audio_nodes import FrequencySpectrumNode, SCIPY_AVAILABLE
        
        if not SCIPY_AVAILABLE:
            print("\nScipy not available - skipping frequency analysis demo")
            print("Install with: pip install scipy")
            return
        
        # Generate a 440 Hz tone
        print("\nGenerating 440 Hz test tone...")
        gen_node = GenerateSineWaveNode(0, 0)
        set_input(gen_node, 0, 440.0)
        set_input(gen_node, 1, 1.0)
        set_input(gen_node, 2, 44100)
        set_input(gen_node, 3, 0.5)
        gen_node.compute()
        audio = gen_node.values["audio"].value
        
        # Analyze spectrum
        print("Analyzing frequency spectrum...")
        fft_node = FrequencySpectrumNode(0, 0)
        set_input(fft_node, 0, audio, AnyType())
        fft_node.compute()
        
        frequencies = fft_node.values["frequencies"].value
        magnitudes = fft_node.values["magnitudes"].value
        
        # Find peak
        max_mag_idx = magnitudes.index(max(magnitudes))
        peak_freq = frequencies[max_mag_idx]
        
        print(f"\nPeak frequency detected: {peak_freq:.2f} Hz")
        print(f"Expected: 440.00 Hz")
        print(f"Error: {abs(peak_freq - 440.0):.2f} Hz")
        
    except ImportError:
        print("\nScipy not available - skipping frequency analysis demo")
        print("Install with: pip install scipy")


def main():
    """Run all audio demos."""
    print("=" * 60)
    print("ViPr Category 12: Audio Processing Demo")
    print("=" * 60)
    
    demo_waveform_generation()
    demo_audio_effects()
    demo_mixing()
    demo_musical_scale()
    demo_frequency_analysis()
    
    print("\n" + "=" * 60)
    print("Demo complete!")
    print("Audio files saved to: audio_demos/")
    print("=" * 60)


if __name__ == "__main__":
    main()
