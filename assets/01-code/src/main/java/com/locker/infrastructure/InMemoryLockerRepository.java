package com.locker.infrastructure;

import com.locker.domain.LockerCell;

public class InMemoryLockerRepository {
    public LockerCell find(String code) {
        return new LockerCell(code, "IDLE");
    }
}
