package com.fruitfly.brain.pipeline;

public abstract class SystemFrame extends Frame {
    @Override
    public FramePriority priority() {
        return FramePriority.SYSTEM;
    }
}
