package model;

/** Base class of the Vehicle hierarchy.
 *  db4o stores plain Java objects: no annotations, no mapping files.
 *  The inheritance Vehicle -> NewVehicle / UsedVehicle is preserved
 *  natively by the object database. */
public class Vehicle {
    private int    vehicleId;
    private String brand;
    private String model;
    private int    year;
    private double price;
    private String color;
    private int    mileage;
    private String status;          // available / reserved / sold
    private Supplier supplier;      // direct object reference (no FK!)

    public Vehicle() {}             // required by db4o

    public Vehicle(int vehicleId, String brand, String model, int year,
                   double price, String color, int mileage, Supplier supplier) {
        this.vehicleId = vehicleId;
        this.brand     = brand;
        this.model     = model;
        this.year      = year;
        this.price     = price;
        this.color     = color;
        this.mileage   = mileage;
        this.status    = "available";
        this.supplier  = supplier;
    }

    public int    getVehicleId() { return vehicleId; }
    public String getBrand()     { return brand; }
    public String getModel()     { return model; }
    public int    getYear()      { return year; }
    public double getPrice()     { return price; }
    public String getColor()     { return color; }
    public int    getMileage()   { return mileage; }
    public String getStatus()    { return status; }
    public Supplier getSupplier(){ return supplier; }

    public void setBrand(String brand) { this.brand = brand; }
    public void setStatus(String status) { this.status = status; }

    @Override
    public String toString() {
        return String.format("[%d] %s %s (%d) - %.2f DZD - %s",
                vehicleId, brand, model, year, price, status);
    }
}
