package com.fruitfly.brain.pipeline;

import java.lang.reflect.Method;

/**
 * Virtual-thread helper: uses Thread.ofVirtual() on Java 21+,
 * falls back to plain daemon platform threads on Java 17.
 */
public final class Vt {
    private Vt() {}

    public static Thread start(String name, Runnable task) {
        try {
            Method ofVirtual = Thread.class.getMethod("ofVirtual");
            Object builder = ofVirtual.invoke(null);
            Method nameM = builder.getClass().getMethod("name", String.class);
            builder = nameM.invoke(builder, name);
            Method startM = builder.getClass().getMethod("start", Runnable.class);
            return (Thread) startM.invoke(builder, task);
        } catch (ReflectiveOperationException e) {
            Thread t = new Thread(task, name);
            t.setDaemon(true);
            t.start();
            return t;
        }
    }

    public static Thread unstarted(String name, Runnable task) {
        try {
            Method ofVirtual = Thread.class.getMethod("ofVirtual");
            Object builder = ofVirtual.invoke(null);
            Method nameM = builder.getClass().getMethod("name", String.class);
            builder = nameM.invoke(builder, name);
            Method unstartedM = builder.getClass().getMethod("unstarted", Runnable.class);
            return (Thread) unstartedM.invoke(builder, task);
        } catch (ReflectiveOperationException e) {
            Thread t = new Thread(task, name);
            t.setDaemon(true);
            return t;
        }
    }
}
