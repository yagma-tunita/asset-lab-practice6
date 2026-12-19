package com.locker.domain;

public class LockerCell {
    private final String code;
    private String state;
    public LockerCell(String code, String state) {
        this.code = code;
        this.state = state;
    }
    public String getCode() { return code; }
    public String getState() { return state; }
    public void setState(String state) { this.state = state; }
}
