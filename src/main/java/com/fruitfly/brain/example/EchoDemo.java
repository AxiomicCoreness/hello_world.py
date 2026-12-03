package com.fruitfly.brain.example;

import com.fruitfly.brain.pipeline.Frame;
import com.fruitfly.brain.pipeline.FrameDirection;
import com.fruitfly.brain.pipeline.FrameProcessor;
import com.fruitfly.brain.pipeline.Pipeline;
import com.fruitfly.brain.pipeline.PipelineWorker;
import com.fruitfly.brain.pipeline.frames.InputAudioRawFrame;
import com.fruitfly.brain.pipeline.frames.InterruptionFrame;
import com.fruitfly.brain.pipeline.frames.OutputAudioRawFrame;

import java.util.List;

public final class EchoDemo {

    static final class EchoProcessor extends FrameProcessor {
        @Override
        public void process(Frame frame, FrameDirection dir) {
            if (frame instanceof InputAudioRawFrame in) {
                OutputAudioRawFrame out = new OutputAudioRawFrame();
                out.audio = in.audio.clone();
                out.sampleRate = in.sampleRate;
                out.channels = in.channels;
                forward(out, FrameDirection.DOWNSTREAM);
            } else {
                forward(frame, dir);
            }
        }
    }

    static final class CountingSink implements Pipeline.Sink.Listener {
        int frames = 0;

        @Override
        public void onFrame(Frame f) {
            frames++;
            if (frames <= 3 || frames % 25 == 0) {
                System.out.println("sink: #" + frames + " " + f.name());
            }
        }
    }

    public static void main(String[] args) throws Exception {
        CountingSink sink = new CountingSink();
        Pipeline pipeline = new Pipeline(
                List.of(new EchoProcessor()),
                sink
        );

        PipelineWorker worker = new PipelineWorker(pipeline);
        worker.start();

        for (int i = 0; i < 100; i++) {
            InputAudioRawFrame f = new InputAudioRawFrame();
            f.audio = new short[160];
            f.sampleRate = 16000;
            f.channels = 1;
            worker.queue(f);
        }

        // Mid-stream interruption - system frames win the priority queue.
        InterruptionFrame interruption = new InterruptionFrame();
        worker.queue(interruption);

        worker.requestStop();
        worker.awaitCompletion();

        System.out.println("total frames through sink: " + sink.frames);
    }
}
