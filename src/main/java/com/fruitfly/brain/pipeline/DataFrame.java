package com.fruitfly.brain.pipeline;

public abstract class DataFrame extends Frame {
    @Override
    public FramePriority priority() {
        return FramePriority.NORMAL;
    }
}
