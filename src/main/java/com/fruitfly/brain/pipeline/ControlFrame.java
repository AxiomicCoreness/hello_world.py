package com.fruitfly.brain.pipeline;

public abstract class ControlFrame extends Frame {
    @Override
    public FramePriority priority() {
        return FramePriority.NORMAL;
    }
}
