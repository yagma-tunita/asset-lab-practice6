package com.locker.domain;

public class PickupOrder {
    private final String orderId;
    private final String lockerCode;
    public PickupOrder(String orderId, String lockerCode) {
        this.orderId = orderId;
        this.lockerCode = lockerCode;
    }
    public String getOrderId() { return orderId; }
    public String getLockerCode() { return lockerCode; }
}
