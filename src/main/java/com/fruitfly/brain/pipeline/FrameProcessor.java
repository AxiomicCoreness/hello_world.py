package com.fruitfly.brain.pipeline;

import com.fruitfly.brain.pipeline.frames.CancelFrame;
import com.fruitfly.brain.pipeline.frames.EndFrame;
import com.fruitfly.brain.pipeline.frames.ErrorFrame;

import java.util.ArrayDeque;
import java.util.concurrent.locks.Condition;
import java.util.concurrent.locks.ReentrantLock;

public abstract class FrameProcessor {

    protected final ReentrantLock lock = new ReentrantLock();
    protected final Condition notEmpty = lock.newCondition();
    protected final ArrayDeque<Frame> systemQ = new ArrayDeque<>();
    protected final ArrayDeque<Frame> dataQ = new ArrayDeque<>();

    private volatile boolean stopped = false;
    private volatile FrameProcessor prev;
    private volatile FrameProcessor next;
    private volatile boolean directMode = false;

    public void setPrev(FrameProcessor p) {
        this.prev = p;
    }

    public void setNext(FrameProcessor n) {
        this.next = n;
    }

    public FrameProcessor prev() {
        return prev;
    }

    public FrameProcessor next() {
        return next;
    }

    /**
     * Subclasses override. Base implementation is pass-through:
     * system frames and uninterruptible frames forward unchanged;
     * data frames forward unchanged. Overriding is where the work happens.
     */
    public void process(Frame frame, FrameDirection dir) {
        forward(frame, dir);
    }

    /** Push downstream (or upstream if dir == UPSTREAM). */
    public final void forward(Frame frame, FrameDirection dir) {
        FrameProcessor target = (dir == FrameDirection.DOWNSTREAM) ? next : prev;
        if (target == null) {
            return;
        }
        target.enqueue(frame);
    }

    /** Enqueue from any thread. Signals the parked processor. */
    public final void enqueue(Frame frame) {
        if (directMode) {
            process(frame, FrameDirection.DOWNSTREAM);
            return;
        }
        lock.lock();
        try {
            if (frame.priority() == FramePriority.SYSTEM) {
                systemQ.addLast(frame);
            } else {
                dataQ.addLast(frame);
            }
            notEmpty.signal();
        } finally {
            lock.unlock();
        }
    }

    /** Await point. Priority: system queue is checked first on every wakeup. */
    protected final Frame nextFrame() throws InterruptedException {
        lock.lock();
        try {
            while (systemQ.isEmpty() && dataQ.isEmpty() && !stopped) {
                notEmpty.await();
            }
            if (!systemQ.isEmpty()) {
                return systemQ.pollFirst();
            }
            if (!dataQ.isEmpty()) {
                return dataQ.pollFirst();
            }
            return null;
        } finally {
            lock.unlock();
        }
    }

    /** Never parks. Returns null if no system frame is pending. */
    protected final Frame pollSystemNow() {
        lock.lock();
        try {
            return systemQ.pollFirst();
        } finally {
            lock.unlock();
        }
    }

    public final void setDirectMode(boolean on) {
        this.directMode = on;
    }

    public final void stop() {
        lock.lock();
        try {
            stopped = true;
            notEmpty.signal();
        } finally {
            lock.unlock();
        }
    }

    public final boolean isStopped() {
        return stopped;
    }

    /** Runs the loop on the calling thread. Virtual thread is started by PipelineWorker. */
    public final void loop() {
        try {
            while (!stopped) {
                Frame f = nextFrame();
                if (f == null) {
                    break;
                }
                try {
                    process(f, FrameDirection.DOWNSTREAM);
                } catch (Throwable t) {
                    ErrorFrame ef = new ErrorFrame();
                    ef.error = t.getClass().getSimpleName() + ": " + t.getMessage();
                    forward(ef, FrameDirection.UPSTREAM);
                }
                if (f instanceof EndFrame || f instanceof CancelFrame) {
                    stop();
                }
            }
        } catch (InterruptedException ie) {
            Thread.currentThread().interrupt();
        }
    }
}
