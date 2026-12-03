package com.fruitfly.brain.pipeline.frames;

import com.fruitfly.brain.pipeline.DataFrame;

public final class OutputAudioRawFrame extends DataFrame {
    public short[] audio = new short[0];
    public int sampleRate = 16000;
    public int channels = 1;
}
