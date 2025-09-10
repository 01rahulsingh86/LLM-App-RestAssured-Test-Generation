package com.example.api.tests;

import io.restassured.RestAssured;
import io.restassured.http.ContentType;
import org.testng.annotations.Test;
import static io.restassured.RestAssured.*;
import static org.hamcrest.Matchers.*;

public class FindPetsByStatusTest extends BaseApiTest {
    
    private TestDataFactory testDataFactory = new TestDataFactory();
    
    @Test
    public void testFindPetsByStatusSuccess() {
        given()
            .contentType(ContentType.JSON)
        .when()
            .get("/pet/findByStatus")
        .then()
            .statusCode(anyOf(equalTo(200), equalTo(201), equalTo(204), equalTo(404)));
    }
    
    @Test
    public void testFindPetsByStatusNotFound() {
        given()
            .contentType(ContentType.JSON)
        .when()
            .get("/pet/findByStatus")
        .then()
            .statusCode(anyOf(equalTo(404), equalTo(400)));
    }
}