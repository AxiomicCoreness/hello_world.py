package com.fruitfly.brain.pipeline;

import com.fruitfly.brain.pipeline.frames.EndFrame;
import com.fruitfly.brain.pipeline.frames.StartFrame;

import java.util.concurrent.CountDownLatch;
import java.util.concurrent.atomic.AtomicBoolean;

public final class PipelineWorker {

    private final Pipeline pipeline;
    private final CountDownLatch done = new CountDownLatch(1);
    private final AtomicBoolean shutdown = new AtomicBoolean(false);
    private final Thread runner;

    public PipelineWorker(Pipeline pipeline) {
        this.pipeline = pipeline;
        this.runner = Vt.unstarted("pipeline-worker", this::run);
    }

    public Pipeline pipeline() {
        return pipeline;
    }

    public void start() {
        StartFrame sf = new StartFrame();
        pipeline.feed(sf);
        pipeline.startProcessors();
        runner.start();
    }

    /** Enqueue a frame from a transport or codec. */
    public void queue(Frame f) {
        pipeline.feed(f);
    }

    public void requestStop() {
        shutdown.set(true);
        pipeline.feed(new EndFrame());
    }

    /** Block until the pipeline reaches EndFrame or CancelFrame. */
    public void awaitCompletion() throws InterruptedException {
        done.await();
    }

    private void run() {
        try {
            // Supervisor only: real work is on processor virtual threads.
            while (!shutdown.get()) {
                Thread.sleep(50);
                if (!alive()) {
                    break;
                }
            }
            // Brief drain window so EndFrame can propagate through processors.
            Thread.sleep(100);
        } catch (InterruptedException ie) {
            Thread.currentThread().interrupt();
        } finally {
            pipeline.stopProcessors();
            done.countDown();
        }
    }

    private boolean alive() {
        return !Thread.currentThread().isInterrupted();
    }
}
