package com.locker.application;

public interface CellService {
    String getStatus(String code);
    boolean open(String code);
}
