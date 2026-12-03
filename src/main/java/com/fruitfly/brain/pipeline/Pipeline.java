package com.fruitfly.brain.pipeline;

import java.util.ArrayList;
import java.util.List;

public final class Pipeline extends FrameProcessor {

    public static final class Source extends FrameProcessor {
        public Source() {
            setDirectMode(true);
        }

        @Override
        public void process(Frame frame, FrameDirection dir) {
            forward(frame, dir);
        }
    }

    public static final class Sink extends FrameProcessor {
        public interface Listener {
            void onFrame(Frame f);
        }

        private final Listener listener;

        public Sink(Listener l) {
            this.listener = l;
            setDirectMode(true);
        }

        @Override
        public void process(Frame frame, FrameDirection dir) {
            if (listener != null) {
                listener.onFrame(frame);
            }
        }
    }

    private final Source source = new Source();
    private Sink sink;
    private final List<FrameProcessor> processors;

    public Pipeline(List<FrameProcessor> processors, Sink.Listener sinkListener) {
        this.processors = new ArrayList<>(processors);
        this.sink = new Sink(sinkListener);
        link();
    }

    private void link() {
        List<FrameProcessor> chain = new ArrayList<>();
        chain.add(source);
        chain.addAll(processors);
        chain.add(sink);
        for (int i = 0; i < chain.size(); i++) {
            chain.get(i).setPrev(i > 0 ? chain.get(i - 1) : null);
            chain.get(i).setNext(i + 1 < chain.size() ? chain.get(i + 1) : null);
        }
    }

    public Source source() {
        return source;
    }

    public Sink sink() {
        return sink;
    }

    @Override
    public void process(Frame frame, FrameDirection dir) {
        source.process(frame, dir);
    }

    public void startProcessors() {
        for (FrameProcessor p : processors) {
            Vt.start("proc-" + p.getClass().getSimpleName(), p::loop);
        }
    }

    public void stopProcessors() {
        for (FrameProcessor p : processors) {
            p.stop();
        }
    }

    public void feed(Frame f) {
        source.enqueue(f);
    }
}
