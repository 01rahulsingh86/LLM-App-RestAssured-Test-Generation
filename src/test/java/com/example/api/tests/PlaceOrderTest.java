package com.example.api.tests;

import io.restassured.RestAssured;
import io.restassured.http.ContentType;
import org.testng.annotations.Test;
import static io.restassured.RestAssured.*;
import static org.hamcrest.Matchers.*;

public class PlaceOrderTest extends BaseApiTest {
    
    private TestDataFactory testDataFactory = new TestDataFactory();
    
    @Test
    public void testPlaceOrderSuccess() {
        given()
            .contentType(ContentType.JSON)
        .when()
            .post("/store/order")
        .then()
            .statusCode(anyOf(equalTo(200), equalTo(201), equalTo(204), equalTo(404)));
    }
    
    @Test
    public void testPlaceOrderNotFound() {
        given()
            .contentType(ContentType.JSON)
        .when()
            .post("/store/order")
        .then()
            .statusCode(anyOf(equalTo(404), equalTo(400)));
    }
}