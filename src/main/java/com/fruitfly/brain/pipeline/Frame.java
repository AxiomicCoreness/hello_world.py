package com.fruitfly.brain.pipeline;

import java.util.HashMap;
import java.util.Map;
import java.util.OptionalLong;
import java.util.concurrent.atomic.AtomicLong;

public abstract class Frame {

    private static final AtomicLong SEQ = new AtomicLong(0);

    public final long id = SEQ.incrementAndGet();
    public final OptionalLong ptsNs = OptionalLong.empty();
    public final Map<String, Object> meta = new HashMap<>();

    public abstract FramePriority priority();

    /** True for frames that implement {@link Uninterruptible}. */
    public boolean uninterruptible() {
        return this instanceof Uninterruptible;
    }

    public String name() {
        return getClass().getSimpleName();
    }
}
