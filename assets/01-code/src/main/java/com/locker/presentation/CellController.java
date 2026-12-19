package com.locker.presentation;

import com.locker.application.CellService;

public class CellController {
    private final CellService cellService;

    public CellController(CellService cellService) {
        this.cellService = cellService;
    }

    public String getCellStatus(String code) {
        return cellService.getStatus(code);
    }

    public boolean openCell(String code) {
        return cellService.open(code);
    }
}
